# Send the readings with the claim

Run the [Fourth Clamp story](the-fourth-clamp.md) with two local Rust agents.

```sh
./sema demo fourth-clamp
```

To run Nell on the [Rattle agent](../../rattle/README.md), use
`./sema demo fourth-clamp --rattle ./sema-rattle` in the combined
package on x86-64 Linux with AVX2, Python 3 and PyNaCl.

The ship says four clamps are open. Nell asks for the observations. The
demo generates four temporary Ed25519 keys outside both agents and gives
each agent the same public policy. Only the simulated sensors sign readings.
The agents agree on the full `EffectBarrier` definition and Rattle rule,
then exchange JSON over MCP. `./sema demo library` includes this scene.
The [Claims](../manuals/claims.md) predicate `EffectsCountedOnce` answers
a question about counts. Each agent replays it first on the reported
numbers and then on the independently verified counts. A plain
`sema_replay_claim` call cannot verify signatures.

| What the ship supplies | What Nell can conclude |
| --- | --- |
| Only the number four | The existing count predicate accepts it. There is no evidence about D. |
| Signed readings A B C C | Four valid signatures, three distinct effects. D is missing. |
| C's second reading relabeled as D | Signature verification fails. |
| Signed readings A B C D | The four configured sources reported the expected values for this run. |

This version supports the Bootstrap `EffectBarrier` rule. Use it when
each required effect has a designated observer and an expected value.
For example, separate workers can report the version they actually loaded
after a deployment. Each worker signs its measured version, even if it is
the wrong one. A command acknowledgement alone earns no credit.

## Set up the run

Before issuing commands, the operator chooses a fresh run ID, a target,
an inclusive window in Unix milliseconds and the complete list of effects.
Give every observer a different source ID and Ed25519 key. Provision
the expected public keys through a trusted channel. The receiver must
choose its own policy independently of the peer packet.

This example shows the policy shape for one effect. Replace the illustrative
times, run, target and public key with those from the actual deployment.
Add one entry per additional effect to `required`.

```json
{
  "run": "departure-8275",
  "target": "saturn-liner",
  "start_ms": 1800000000000,
  "deadline_ms": 1800000060000,
  "required": {
    "A": {"source": "jaw-A", "key": "<64 lowercase hex characters>", "expected": "open"}
  }
}
```

Set `SEMA_EVIDENCE_POLICY` to the **JSON text** on the sensor, sender and
receiver hosts. Launch Rust with `./sema mcp` and Rattle with
`./sema-rattle mcp`. Add `--with-claims` if the agents should also replay
Claims. The Rattle launcher delegates only public-key and signature checks
to PyNaCl. The two signed evidence tools appear only in configured Bootstrap
sessions. In Rust, use
`Sema::open(None)?.with_evidence_policy(policy_json)?`. Start another
session with a new policy for the next run. Only public information
belongs in this configuration.

## Sign, send and verify

1. Each sensor measures locally. The Rust helper `sema_native::sign_reading`
   and the [independent Python example](../../examples/sign_reading.py)
   produce the same wire format. Keep each private key on its own host.
   The example requires Python 3.10+ and `cryptography>=40`. It reads the
   locally installed rule descriptor from stdin. With the policy above and
   an actual reading of `open`, the invocation is

   ```sh
   ./sema variant EffectBarrier | python3 examples/sign_reading.py --key sensor-A.pem --effect A --value open
   ```

2. The collecting agent calls `sema_create_claim` with `claimed_count` and
   `readings`, an array containing the signed objects. It forwards the entire
   returned packet. Packaging checks the readings but leaves the stated
   count intact so the receiver can challenge it.
3. The receiving agent passes that object as the sole `packet` argument
   to `sema_verify_claim`. Even if the sender bypasses the packaging tool,
   the receiver verifies every reading again using its own policy.

For the CLI, put the sender's JSON arguments in `claim.json`. Transfer
only `packet.json` between the two machines. The native CLI accepts the
raw packet over stdin. The sender and receiver each load their own policy.

```sh
./sema create_claim - < claim.json > packet.json
./sema verify_claim - < packet.json
```

Proceed only on a successful call with top-level `result` equal to `PASS`.
A well-formed disagreement returns `FAIL` with a successful command exit.
Missing policy, stale bindings, invalid signatures, malformed objects and
out-of-window readings produce errors. Treat every error as a refusal.

Inspect `established`, `missing`, `contradicted` and `duplicates` to see
which effects account for the result. `verified_signatures` includes
retransmissions and acknowledgements. `established_count` counts distinct
effects with the required value and no contrary reading. Any conflicting
measurement blocks that effect for this run, regardless of arrival order.
The receiver derives the six `inputs` and runs the existing predicate.
A pass requires both `claim_matches` and `check.predicate_result`.

## What remains the caller's responsibility

The signature covers an individual observation and its policy. The
transport must authenticate the forwarding agent if that identity matters.
A sender can omit a later contrary observation. A sensor can be wrong.
Where completeness matters, obtain independent current readings or check
a trusted log. Sema does not perform the requested action.

The receiver checks its own clock. Each observation must fall within the
window and cannot be in the future. Rechecking the same packet in the same
live run is allowed. Use unique run IDs, synchronized clocks and a separate
one-time action guard where repeated execution would be harmful.

Rattle's contracts cover the predicate on typed inputs and the
[effect transitions and final gate](../../rattle/effects/src/lib.rt).
The peers use separate signature libraries. Their observation handling,
binding checks and recounts are tested with signed packets in both
directions. No card hashes or rule digests change when observations change.

## Wire format

The packet has exactly `schema` (`sema-effect-claim-v1`), `ref` (full
card ID), `variant_sha256`, `policy_sha256`, `run`, `target`,
`claimed_count` (unsigned 32-bit) and `readings`. Each reading has exactly
`run`, `target`, `effect`, `source`, `at_ms`, `kind` (`reading` or `ack`),
`value` and `signature`. All labels and measured values are 1–128 characters
from `[A-Za-z0-9_.:-]`. Timestamps are integers from zero through
2⁵³ − 1. One policy has 1–256 effects. One packet allows up to 1,024
readings. Duplicate JSON keys are invalid.

Encode both arrays below as compact UTF-8 JSON with no whitespace or
trailing newline. The policy digest is the lowercase SHA-256 hex of the
first array. Its final element is a list of rows sorted by effect ID in
ASCII order. The Ed25519 signature covers the bytes of the second array.
Keys and signatures use raw bytes in lowercase hex, 32 and 64 bytes
respectively.

```text
["sema-effect-policy-v1",ref,variant_sha256,run,target,start_ms,deadline_ms,[[effect,source,key,expected],...]]
["sema-effect-reading-v1",policy_sha256,run,target,effect,source,at_ms,kind,value]
```

The [integration test](../../rust/tests/evidence.py) provisions temporary
keys, signs observations in Python and verifies the packets in two native
processes. It also checks omissions, conflicting values, relabeling and
attempts to replace the receiver's policy.
