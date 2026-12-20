"""Sign one EffectBarrier observation at the source (Python 3.10+, cryptography>=40).

Use the operator's SEMA_EVIDENCE_POLICY and a trusted local rule descriptor.
For example, after sensor A measures an open clamp, run on the sensor host

    ./sema variant EffectBarrier | python3 examples/sign_reading.py \
        --key sensor-A.pem --effect A --value open

Send the JSON output to the collecting agent. The key stays with the sensor.
Do not expose this command as a remote signing service.
"""

import argparse
import getpass
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import load_pem_private_key


def compact(fields: list) -> bytes:
    return json.dumps(fields, allow_nan=False, separators=(",", ":")).encode("utf-8")


def label(value: str) -> str:
    if not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,128}", value):
        raise ValueError("Invalid evidence label")
    return value


def policy_digest(policy: dict, rule: dict) -> str:
    """Reconstruct the native policy commitment independently, including every source key."""
    ref = rule["variant"]["ref"]
    variant = rule["variant_sha256"]
    if not re.fullmatch(r"sema:EffectBarrier#mh:SHA-256:[0-9a-f]{64}", ref) or not re.fullmatch(
        r"[0-9a-f]{64}", variant
    ):
        raise ValueError("Expected the local EffectBarrier rule and its full digest")
    if set(policy) != {"run", "target", "start_ms", "deadline_ms", "required"}:
        raise ValueError("Invalid evidence policy fields")
    if not 1 <= len(policy["required"]) <= 256:
        raise ValueError("A policy needs 1 to 256 required effects")
    if any(
        type(t) is not int or not 0 <= t < 2**53
        for t in (policy["start_ms"], policy["deadline_ms"])
    ):
        raise ValueError("Invalid policy time")
    required = []
    sources, keys = set(), set()
    for effect, row in sorted(policy["required"].items()):
        if set(row) != {"source", "key", "expected"} or not re.fullmatch(
            r"[0-9a-f]{64}", row["key"]
        ):
            raise ValueError("Invalid effect requirements")
        if row["source"] in sources or row["key"] in keys:
            raise ValueError("Each effect needs a distinct source and public key")
        sources.add(row["source"])
        keys.add(row["key"])
        required.append([label(effect), label(row["source"]), row["key"], label(row["expected"])])
    fields = [
        "sema-effect-policy-v1",
        ref,
        variant,
        label(policy["run"]),
        label(policy["target"]),
        policy["start_ms"],
        policy["deadline_ms"],
        required,
    ]
    return hashlib.sha256(compact(fields)).hexdigest()


def sign_reading(
    key: Ed25519PrivateKey,
    policy: dict,
    rule: dict,
    effect: str,
    value: str,
    *,
    kind: str = "reading",
    at_ms: int | None = None,
) -> dict:
    """Sign the local measurement, even when it differs from the expected value."""
    row = policy["required"][effect]
    if key.public_key().public_bytes_raw().hex() != row["key"]:
        raise ValueError("The key does not match the authorized source for this effect")
    if kind not in ("reading", "ack"):
        raise ValueError("Invalid reading kind")
    if at_ms is None:
        at_ms = time.time_ns() // 1_000_000
    if type(at_ms) is not int or not policy["start_ms"] <= at_ms <= policy["deadline_ms"]:
        raise ValueError("Reading outside the authorized window")
    # Keep fields in the wire order required by sema-effect-reading-v1.
    reading = {
        "run": policy["run"],
        "target": policy["target"],
        "effect": effect,
        "source": row["source"],
        "at_ms": at_ms,
        "kind": kind,
        "value": label(value),
    }
    fields = ["sema-effect-reading-v1", policy_digest(policy, rule), *reading.values()]
    return {**reading, "signature": key.sign(compact(fields)).hex()}


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON field")
    return result


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--key", required=True, type=Path, help="Local Ed25519 PEM file")
    parser.add_argument("--encrypted", action="store_true", help="Prompt for the PEM passphrase")
    parser.add_argument("--effect", required=True)
    parser.add_argument("--value", required=True)
    parser.add_argument("--kind", choices=("reading", "ack"), default="reading")
    args = parser.parse_args()
    try:
        policy = json.loads(os.environ["SEMA_EVIDENCE_POLICY"], object_pairs_hook=unique_fields)
        rule = json.load(sys.stdin, object_pairs_hook=unique_fields)
        password = getpass.getpass("PEM passphrase: ").encode() if args.encrypted else None
        key = load_pem_private_key(args.key.read_bytes(), password)
        if not isinstance(key, Ed25519PrivateKey):
            raise ValueError("An Ed25519 private key is required")
        print(json.dumps(sign_reading(key, policy, rule, args.effect, args.value, kind=args.kind)))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
