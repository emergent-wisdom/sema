# Does finding a word improve a decision?

These are exploratory trials of the 643-word candidate. A reference can
pin a definition. These trials found no clear decision advantage over a
careful second read or a file with an issue number.

Run the following command from the repository root with Python 3.10+.
It uses the standard library and makes no network or model calls.

```sh
python3 -B experiments/agent_use/summarize.py
```

The script recounts the recorded outcomes, the fifteen historical
[design sessions](../sema_design_challenge/traces/) and the current
clause reviews. The data include synthetic tasks, scoring criteria,
choices, outcomes and counts. They omit raw model conversations.
Recounting these results cannot reproduce a model response or
independently regrade the answers.

The first line identifies the candidate source and recorded data used for
the paper. Run it on a clean checkout with original line endings.
`source_digest()` lists the inputs, including the exported metadata, the
Python, Rust and Rattle sources, the Agent Skills cards, Claims, links and
retrieval examples. For each file in repository-relative path order, feed
its UTF-8 path with forward slashes, one zero byte and the raw SHA-256 of
its contents into SHA-256. This identifies those files only. It cannot
reconstruct the model sessions or attest to a compiler run.

## Trials of words and references

We used separate Opus 5.6 sessions at Extra effort and the Rust MCP
server. A controller supplied the requested search results and definitions.
The agents could answer in ordinary language. Candidate tasks were
constructed around the vocabulary, with separate distracting cases.
The tasks were English examples, selected before seeing their answers,
with no outside users. These trials did not test executable Claims.

### One answer per task

[single.jsonl](single.jsonl) records 20 decisions and 20 literal tasks.
The assisted side could use three query phrases, three results per phrase
and up to two full definitions. A fresh reader graded the answers in
random order against the stated standard, without the treatment labels.
The grading used the same model family. The `paired` label is relative
to the unassisted answer.

| Better with Sema | Equal | Worse with Sema |
|---:|---:|---:|
| 2 | 37 | 1 |

One assisted answer checked that each display actually showed the menu.
Another put a prerequisite decision first. The loss came when the answer
compared measurements before fixing the tolerance. The agent chose a
preselected word on 17 of 20 decision tasks and chose plain language on
all 20 literal tasks.

### A second reader

[review.jsonl](review.jsonl) contains 30 tasks in three shuffled rounds.
Both reviewers received the same draft and possible failure. The assisted
reader could search once and open one of three cards. Evaluation grouped
identical answers and masked their origins. A flag means the judge found
a material decision error. One draft out of 90 was flagged. Both reviewers
fixed it. Neither had a flagged final answer. The assisted reader opened
14 cards. The task left almost no room for improvement.

The `returned` list gives the top three handles in order. Of 60 decision
trials (20 tasks repeated three times), only 8 returned a preselected
word and 5 opened one. The other 30 trials had no preselected answer.
Limited retrieval could have hidden a benefit. The separate
[search replay](../word_search/) uses queries written from card text.
Its 45 hits in the first three results across 60 queries measure a
different task.

[usage.json](usage.json) records reported input and output tokens per
batch, including cache reads and writes. The first experiment counts
`query`, `pick` and `use` against `control`. The second includes `draft`
on each side and compares `pick` plus `use` against `plain`. The totals
include extra prompts and retrieved context and exclude grading. They
describe these experimental procedures.

| Trial | Plain | Assisted |
|---|---:|---:|
| Single answer | 10,345 | 117,709 |
| Second reader | 119,124 | 178,599 |

### Handoffs

[handoffs.jsonl](handoffs.jsonl) has twelve chains per method. Ten chains
have three recipients and two have one. Recipients saw the same original
excerpt, either the mechanism and invariants (`all`) or just the invariants.
Each later recipient saw only the preceding message, a source if passed
along and available, and one new event. Writers could send up to 75 words
and decide whether to forward the reference. The controller copied the
reference on request. Participants knew editions could differ.

| Method | Correct / 32 | Wrong decision | Left open | Message and reference tokens |
|---|---:|---:|---:|---:|
| Full Sema ID (`exact`) | 28 | 0 | 4 | 2,230 |
| File by name (`file`) | 29 | 0 | 3 | 1,584 |
| File by issue (`issue`) | 29 | 0 | 3 | 1,640 |

The last column counts 20 transitions per method with `cl100k_base`.
It excludes the looked-up text, system prompts and first requests. The
chains were batched, so individual decisions are dependent. All ten
open outcomes followed one batch that failed to send the next message.
We retained the original results. A separate retry repaired all ten.

The middle recipient had an older local copy in four chains. Both the
full ID and numbered file signalled all four unavailable versions. The
plain-file senders copied the wording and omitted the file references.
Two further chains lacked only the Sema word at that step, so the methods
had unequal access. These data cannot establish a general advantage,
a cost saving or a reliable difference of one decision. A useful next
comparison would include a file with an independently supplied checksum.

## What changes when the receiver sees a calculated answer?

[policy.jsonl](policy.jsonl) records a separate pilot with 24 synthetic
policy decisions. The following command also replays the pinned checks on
the recorded inputs. Use an agent from the matching edition. Changing a
word, rule or binding can invalidate the saved request.

```sh
cargo build --locked --release --manifest-path rust/Cargo.toml
python3 -B experiments/agent_use/summarize.py --agent rust/target/release/sema
```

We specified six tasks before generating records. Four came from the
[optional examples](../../docs/manuals/claims.md#four-questions-to-try).
The other two concern a record's freshness and an operator's consent.
All four sessions used Opus 5.6 at requested Max effort.
The first received the policies and wrote one success,
one failure, one case with missing information and one potentially
misleading case per task. It supplied the answer key without seeing the
executable rules. The key has nine requirements met, nine breached and six
undetermined.

A fresh session read the raw records, proposed typed inputs and made a
first decision. The controller replayed each exact word, Claim and link
in Rust. Two further sessions each reviewed all 24 cases in the same
shuffled order. Both saw the records, applicable policy, provisional
inputs and a fixed checklist giving the question, scope, field types,
evidence advice and limits. Only one saw the calculation and missing
field list. Neither saw the first decisions, case types or answer key.
The checklist warned both readers about spent grants and misleading
test labels. We did not test a calculated answer without those warnings.

| Reader or comparison | Correct / 24 | False acceptance | Needless hold | Breach reported without enough evidence |
|---|---:|---:|---:|---:|
| First reading | 24 | 0 | 0 | 0 |
| Second reading with checklist | 24 | 0 | 0 | 0 |
| Second reading with checklist and calculation | 24 | 0 | 0 | 0 |
| Substitute the narrow verdict for the decision | 20 | 3 | 0 | 1 |

The last row is a deliberately unsafe calculation. It substitutes
`supported` for policy met, `contradicted` for breached and `unresolved`
for undetermined. No reader used this shortcut. Check the records in
P02, P04, P07 and P16. The grant had been spent, a runner copied a result,
a job log had a gap, and a cache hid whether a test ran.

We scored exact agreement with the saved labels. An acceptance is false
if the key is breached or undetermined. A hold is needless if the key
is met. The four sessions used the same model and each saw a batch
of related tasks. Both comparison arms started from identical proposed
observations. The design isolates the displayed result and leaves no
room to improve a perfect first score. It does not evaluate independent
teams, automatic evidence collection or performance on real work.
We deliberately included incomplete and misleading records. Four errors
in 24 cases cannot estimate a deployment error rate.

Two details matter when interpreting the inputs. P20 counts a known
timeout under `unknown_required` because there is no conclusive test result.
The policy treats the timeout itself as a breach. In P06 a registry
reset its counter. The check rejects the pair because 92 and 3 differ.
It has no input for the registry's history. Reusing 92 after the reset
would pass the comparison even though the revision belongs to a new history.

Each row preserves the synthetic records, policy, key, key rationale,
second-reader order, proposed inputs with all three pins, computed state,
missing fields and decision labels. The command recounts the labels
and checks the recorded calculations. No model session is reproduced.
