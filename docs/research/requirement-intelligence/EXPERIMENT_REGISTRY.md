# RI-1 reproducibility ledger

Source baseline 0804ff92200bb2917a159098a304c3bb39fb5612. [Corpus and live instrument](https://github.com/ursuswh-metamorphic/GuildFlow/commit/e5a132eb936dbb544edfcd93f30f126a670f2c65). [Research code, execution observations and replay tests](https://github.com/ursuswh-metamorphic/GuildFlow/commit/9b629e8e2ae1aa96c52af5d325b3bddf6f47a20f). Prior journal summaries for L1, L3, L4 and L5 matched historical JSON exactly. L2 was recomputed from the original report. No prior approvals used. [Protocol](BENCHMARK_PROTOCOL.md) and [hypotheses](HYPOTHESIS_REGISTER.md) were written locally before their corresponding comparisons. Commits are snapshots, not a third-party preregistration.

| Question | Results | Decision and next discriminator |
|---|---|---|
| H1, H2 | [Development](runs/development-baseline.json) · [validation](runs/validation-baseline.json) · [new units](runs/validation-methods.json) | AD6 wins these surface matches. [Discourse](runs/discourse.json) defeats generalization. Separate long inputs from ellipsis in new cases. |
| H3, H7 | [Development coverage](runs/development-coverage.json) · [validation coverage](runs/validation-coverage.json) | Prefer directional evidence over presence. Independent referent judgments needed. Gate controls test falsified offsets only. |
| H4 | [NDA ranks](runs/contract-ranking.json) · [metrics](runs/contract-retrieval.json) · [development ranks](runs/development-ranking.json) · [validation ranks](runs/validation-ranking.json) | BM25 useful on NDAs, insufficient recall. Test aligned unit/limit pairs. |
| H5 | [One-shot records](runs/live.json) · [scores](runs/live-score.json) | Repeated inventory made same mistakes. Next vary input shape and case batching with matched calls. |
| H6 | [Methods](runs/development-methods.json) · [pressure panel](runs/challenge.json) | Selectivity improved apparent precision but unsafe positives persisted. Independent semantic evidence needed. |
| H8 | [Structural alarms](runs/alarms.json) | Excessive holds. Do not promote. |

## Offline reproduction

Run in a disposable checkout from backend with the locked GuildFlow environment. The upstream probe additionally used Python 3.12.14 with NumPy 2.3.5 and the pinned checkouts listed in [the source report](../REPRODUCTION_REPORT.md). Keep those checkouts outside Git. The first upstream attempt hit a blocked lazy NumPy import, then an incorrect pool root. Warm reductions and the explicit ReqLens subdirectory fixed both without permitting module initialization. The initial test transport rejected a provider cap above four. The driver now uses a one-call provider per stage, class-wide pacing and a single outer reservation ledger. Mock results were never used for model quality.

```sh
python -m scripts.ri.dataset
python -m scripts.ri.upstream "$PINNED_RESEARCH_ROOT"
python -m scripts.ri.baseline development
python -m scripts.ri.retrieval development
python -m scripts.ri.retrieval contract "$PINNED_RESEARCH_ROOT/contract-nli"
python -m scripts.ri.experiment development
python -m scripts.ri.baseline validation
python -m scripts.ri.retrieval validation
python -m scripts.ri.experiment validation
python -m scripts.ri.challenge
python -m scripts.ri.discourse
python -m scripts.ri.audit
python -m scripts.ri.live_score
python -m pytest -q tests/test_requirement_intelligence.py tests/test_ri_live.py tests/test_scope_replay.py tests/test_scope_review.py
```

The analytical commands regenerate result files including variable local timing. Use the replay tests for read-only checks. Dataset mode verifies existing files and refuses changed author annotations. Contract ranks contain numeric offsets into the original public archive, with query order listed separately. Prior artifact digest pins the ZIP. Full context order is the original document order. Ledger hash validation checks internal integrity, not independent provider attestation.

The spent command was `python -m scripts.ri.live --approved-ri1-free`. Do not reissue. The read-only local journal command is `python -m scripts.ri.live` on the owner host. The report includes no raw provider prose. Product candidates with nonliteral wording retain a digest and verified source intervals, so a semantic regrade of those phrases is impossible. Live words are 1-based into tokenized messages joined with a newline. Human source offsets are message-local, zero-based and end-exclusive.
