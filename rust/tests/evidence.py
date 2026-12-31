"""Exercise the independent Python issuer and actual native CLI and MCP peers.

Run python3 -B rust/tests/evidence.py rust/target/release/sema with cryptography>=40.
"""

import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from interop import ROOT, peer

sys.path.insert(0, str(ROOT / "examples"))
from sign_reading import policy_digest, sign_reading


def issue_from_cli(key, rule, directory):
    """Run the example on a temporary, local sensor before launching either agent."""
    with tempfile.NamedTemporaryFile(dir=directory) as pem:
        pem.write(
            key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            )
        )
        pem.flush()
        command = [
            sys.executable,
            "-B",
            ROOT / "examples/sign_reading.py",
            "--key",
            pem.name,
            "--value",
            "open",
            "--effect",
        ]
        reading = subprocess.check_output(
            [*command, "A"], input=json.dumps(rule), text=True, timeout=15
        )
        wrong_key = subprocess.run(
            [*command, "B"],
            input=json.dumps(rule),
            capture_output=True,
            text=True,
            timeout=15,
        )
        assert wrong_key.returncode and not wrong_key.stdout
        assert "authorized source" in wrong_key.stderr
        return json.loads(reading)


def exercise(binary, cwd):
    now = time.time_ns() // 1_000_000
    keys = {effect: Ed25519PrivateKey.generate() for effect in "DCBA"}
    policy = {
        "run": secrets.token_hex(16),
        "target": "Saturn.1",
        "start_ms": now - 60_000,
        "deadline_ms": now + 300_000,
        # Reverse order here also tests canonical sorting across the two runtimes.
        "required": {
            effect: {
                "source": f"sensor-{effect}",
                "key": key.public_key().public_bytes_raw().hex(),
                "expected": "open",
            }
            for effect, key in keys.items()
        },
    }
    descriptor = subprocess.check_output([binary, "variant", "EffectBarrier"], cwd=cwd, timeout=30)
    rule = json.loads(descriptor)

    for field in ("key", "source"):
        reused = deepcopy(policy)
        reused["required"]["B"][field] = policy["required"]["A"][field]
        try:
            sign_reading(keys["A"], reused, rule, "A", "open")
        except ValueError as exc:
            assert "distinct source" in str(exc)
        else:
            raise AssertionError(f"Python signer accepted duplicate {field}")
        invalid = subprocess.run(
            [binary, "create_claim", '{"claimed_count":0,"readings":[]}'],
            cwd=cwd,
            env={**os.environ, "SEMA_EVIDENCE_POLICY": json.dumps(reused)},
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert invalid.returncode and "distinct source" in invalid.stderr

    # Anyone can sign for a point of small order, and one signature can count as
    # valid here and as invalid there for a key outside the prime-order group.
    for key in (
        "01" + "00" * 31,
        "e41e6689d7bfa3a2e42f7fdf63b8126834ad2246042ceae981f313a41bcee2f4",
        "f0" + "ff" * 30 + "7f",
    ):
        unusual = deepcopy(policy)
        unusual["required"]["B"]["key"] = key
        invalid = subprocess.run(
            [binary, "create_claim", '{"claimed_count":0,"readings":[]}'],
            cwd=cwd,
            env={**os.environ, "SEMA_EVIDENCE_POLICY": json.dumps(unusual)},
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert invalid.returncode and "Invalid Ed25519 public key" in invalid.stderr, key

    def observe(effect, value="open", **options):
        return sign_reading(keys[effect], policy, rule, effect, value, **options)

    with patch.dict(os.environ, SEMA_EVIDENCE_POLICY=json.dumps(policy)):
        a = issue_from_cli(keys["A"], rule, cwd)
        b, c, d = (observe(effect) for effect in "BCD")
        # These processes see only public keys and signed observations.
        with peer(binary, cwd) as ship, peer(binary, cwd) as tug:
            packet = ship("create_claim", claimed_count=4, readings=[a, b, c, d])
            assert packet == {
                "schema": "sema-effect-claim-v1",
                "ref": rule["variant"]["ref"],
                "variant_sha256": rule["variant_sha256"],
                "run": policy["run"],
                "target": policy["target"],
                "policy_sha256": policy_digest(policy, rule),
                "claimed_count": 4,
                "readings": [a, b, c, d],
            }

            def verify(**changes):
                return tug("verify_claim", packet={**packet, **changes})

            good = verify()
            assert good["result"] == "PASS" and good["established_count"] == 4
            assert (
                good["result_scope"] == "signed_observations" and good["verified_signatures"] == 4
            )
            assert good["claim_matches"] and good["check"]["predicate_result"]
            assert not good["missing"] and not good["contradicted"]
            bad = ship("create_claim", claimed_count=4, readings=[a, b, c, c])
            duplicate = tug("verify_claim", packet=bad)
            assert duplicate["result"] == "FAIL" and duplicate["established_count"] == 3
            assert not duplicate["claim_matches"] and not duplicate["check"]["predicate_result"]
            assert duplicate["missing"] == ["D"] and duplicate["duplicates"] == ["C"]
            assert duplicate["inputs"]["n_distinct_required_effects_established"] == 3
            incomplete = verify(claimed_count=3, readings=[a, b, c])
            assert incomplete["claim_matches"] and incomplete["result"] == "FAIL"
            undercount = verify(claimed_count=3)
            assert undercount["result"] == "FAIL" and undercount["check"]["predicate_result"]
            ack = verify(readings=[a, b, c, observe("D", kind="ack")])
            assert ack["result"] == "FAIL" and ack["missing"] == ["D"]
            assert (
                ack["acknowledgements"] == 1
                and ack["inputs"]["n_credited_from_acknowledgement"] == 0
            )
            closed = observe("D", "closed")
            for pair in ([closed, d], [d, closed]):
                conflict = verify(readings=[a, b, c, *pair])
                assert conflict["result"] == "FAIL" and conflict["contradicted"] == ["D"]

            def reject(**changes):
                tug("verify_claim", packet={**packet, **changes}, error=True)

            # Invalid signatures and malformed inputs must fail even when appended
            # after a complete set that would otherwise have passed.
            for field, altered in (
                ("run", "old"),
                ("target", "Saturn.2"),
                ("source", "sensor-B"),
                ("effect", "A"),
                ("value", "closed"),
                ("kind", "ack"),
                ("at_ms", d["at_ms"] - 1),
                ("signature", c["signature"]),
                ("key", policy["required"]["A"]["key"]),
            ):
                reject(readings=[a, b, c, d, {**d, field: altered}])
            reject(readings=[a, b, c, observe("D", at_ms=policy["deadline_ms"])])
            reject(variant_sha256="0" * 64)
            # The previous scope used the same six inputs and predicate. A
            # peer still has to agree to the exact reviewed interpretation.
            reject(
                variant_sha256="4c8e0ac2ef3baa73ce90dddf88296d1597b11b56f9e515dc8999e402d42410a1"
            )
            reject(ref="EffectBarrier")
            reject(run="old")
            reject(target="other-dock")
            reject(policy_sha256="0" * 64)
            reject(policy=policy)
            reject(claimed_count=True)
            tug("verify_claim", packet=packet, policy=policy, error=True)

        # A packet emitted and checked over stdin must match what MCP handled.
        def cli(command, **request):
            output = subprocess.check_output(
                [binary, command, "-"], input=json.dumps(request), text=True, cwd=cwd, timeout=30
            )
            return json.loads(output)

        assert cli("create_claim", claimed_count=4, readings=[a, b, c, d]) == packet
        result = cli("verify_claim", packet=packet)
        assert result["result"] == "PASS" and result["established_count"] == 4
        assert cli("verify_claim", **packet)["result"] == "PASS"
        assert cli("verify_claim", **bad)["result"] == "FAIL"
        # Preserve duplicate-key detection even on the direct packet input path.
        duplicate_key = json.dumps(packet).replace(
            '"claimed_count": 4', '"claimed_count": 3, "claimed_count": 4'
        )
        invalid = subprocess.run(
            [binary, "verify_claim", "-"],
            input=duplicate_key,
            text=True,
            cwd=cwd,
            capture_output=True,
            timeout=30,
        )
        assert invalid.returncode != 0 and not invalid.stdout

    # The receiver must supply its own policy. A sender cannot redefine the
    # expected state, even if it substitutes the new policy digest in the packet.
    policy["required"]["D"]["expected"] = "closed"
    with patch.dict(os.environ, SEMA_EVIDENCE_POLICY=json.dumps(policy)), peer(binary, cwd) as tug:
        tug("verify_claim", packet=packet, error=True)
        tug(
            "verify_claim",
            packet={**packet, "policy_sha256": policy_digest(policy, rule)},
            error=True,
        )
    with patch.dict(os.environ):
        os.environ.pop("SEMA_EVIDENCE_POLICY", None)
        with peer(binary, cwd) as tug:
            tug("verify_claim", packet=packet, error=True)
    print(
        f"Verified Python-signed readings with {binary.name} over MCP and CLI. Rejected false all-clear cases."
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit(
            "Run python3 -B rust/tests/evidence.py path-to-sema with assertions enabled"
        )
    with tempfile.TemporaryDirectory(prefix="sema-evidence-") as directory:
        exercise(Path(sys.argv[1]).resolve(), Path(directory))
