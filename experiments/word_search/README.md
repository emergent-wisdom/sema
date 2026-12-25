# Finding words from ordinary questions

Can an agent find a word without knowing its name? The replay sends fixed
English questions to the local MCP server. For each question it records
the rank of one preselected handle among up to 20 results. Look at the
misses as well as the counts. Another word may also fit.

## Run from the repository root

Use Python 3.10+ and a native Sema binary. Building from this checkout
requires Rust 1.85+ and Cargo. After the build the replay runs offline
without a model, API keys or a user workspace.

```sh
cargo build --locked --release --manifest-path rust/Cargo.toml
python3 -B experiments/word_search/reproduce.py rust/target/release/sema
```

By default the replay lists queries where the target missed the first
five results in either run. Add `--details` for every query. A rank of
`>20` means the target was absent from the returned list.

To compare with an earlier development version of 642 words, use a checkout with its
Git history. The commands leave that version in a temporary directory
under `.local-work` without switching branches.

```sh
mkdir -p .local-work
older=$(mktemp -d .local-work/word-search-XXXXXX)
git archive 58b977ff786c | tar -xf - -C "$older"
cargo build --locked --release --manifest-path "$older/rust/Cargo.toml"
python3 -B experiments/word_search/reproduce.py rust/target/release/sema \
  --baseline "$older/rust/target/release/sema" --details
```

## Recorded Rust results

| Queries and edition | First | First 3 | First 5 | First 10 | First 20 |
|---|---:|---:|---:|---:|---:|
| 60 held out, 642 words | 14 | 17 | 26 | 30 | 34 |
| 60 held out, 643 words | 39 | 45 | 47 | 52 | 53 |
| 20 informal, 642 words | 3 | 4 | 7 | 8 | 11 |
| 20 informal, 643 words | 6 | 10 | 12 | 14 | 15 |

On the held-out set, 21 targets entered the first five and none left.
On the informal set, seven entered and two left. “Practice stopping
while nothing is going wrong” moved `StopDrill` from fifth to seventeenth.
“A value is outside the normal range” moved `Anomaly` from fourth to
outside the first twenty.

## What did the examples add?

To hold the definitions and ranking fixed, use the Python dependencies
from this checkout and the native executable built above.

```sh
python3 -m pip install -e .
python3 -B experiments/word_search/reproduce.py rust/target/release/sema \
  --compare-examples --details
```

The replay loads two independent copies of the 643 cards. It removes
only `_meta.situations` from one copy in memory, checks every full ID in
both copies and runs Python keyword search without embeddings. With
examples present, the complete ordered lists through rank 20 must match
the native server on every query. The database stays unchanged.

| Queries and examples | First | First 3 | First 5 | First 10 | First 20 |
|---|---:|---:|---:|---:|---:|
| 60 held out, without | 13 | 20 | 24 | 32 | 35 |
| 60 held out, with | 39 | 45 | 47 | 52 | 53 |
| 20 informal, without | 4 | 8 | 9 | 9 | 11 |
| 20 informal, with | 6 | 10 | 12 | 14 | 15 |

With examples, 23 targets entered the first five on the held-out set and
none left. On the informal set six entered and three left. The wording
of a question matters even for the same target. Adding examples moved
`StopDrill` from 13th to fifth for “regularly test that our kill switch
really stops things fast enough” and from fourth to 17th for “practice
stopping while nothing is going wrong”. `PerspectiveEnsemble` and
`Incongruity` were the other two losses on the informal set.

## What this measures

The [held-out questions](held-out.json) use a sample of the original
642 handles. We shuffled the sorted names with Python's
`random.Random(93507)`, reserved the first 60 for development and used
the next 60 here. An Opus 5.6 session saw the earlier mechanisms and
invariants without the titles. It wrote one short question per word.
We fixed the ranking before scoring this set. Future changes that use
these questions for tuning need a fresh sample for evaluation.

The [informal questions](informal.json) were written separately during
development. Both files store pairs of expected handle and query. The
test sends only the query to `sema_search`, with a limit of 20.

The comparison between editions changes the definitions, examples and
ranking together. The second comparison measures the contribution of
examples under the current ranking. The same model family helped write
examples and held-out questions, which may share language. Questions
derived from definitions may be easier than spontaneous requests. These
tests leave open whether a reader recognizes a good match, uses the
definition correctly or makes a better decision.
