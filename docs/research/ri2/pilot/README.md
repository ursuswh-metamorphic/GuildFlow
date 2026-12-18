# GuildFlow RI-2: offline research pilot (2026-12-18)

## Status
Two diagnostics executed on externally authored public benchmarks; no GuildFlow product changes, no API calls, no GPU, no model weights downloaded. These are NOT full replications of the papers or product accuracy estimates. Preserve RI-1 results separately.

## Rerun
Python 3.12.16 and scikit-learn 1.8.0 were used. From the extracted directory:
```sh
python -m venv .venv
# activate the environment for your OS
pip install scikit-learn==1.8.0
python fetch_inputs.py
python run_pilot.py
python run_predicates.py
```
Data fetching script is prepared and syntax checked but not network-executed in this environment; initial runs used the GitHub connector's full pinned file contents and equivalent projections. It verifies the exact Git blob SHA-1 for all five input files. The original upstream source and datasets are not distributed here. See upstream licenses and citations in the protocol before reuse.

## Results
**SGD**: both full official test shards 010 and 011, 179 dialogues, 1044 user frames across Hotels_2, Movies_3 and Media_3. Input is the externally annotated gold dialogue acts (INFORM/SELECT), not predicted acts. No gold belief state is exposed to the three compared methods. State is maintained per service. Strict exact canonical slot-set match is NOT the official SGD scorer. The upstream RefPyDST update function is invoked unchanged using its inspected AST node; no learned model code runs.

| Method | exact joint state | slot-set micro F1 | change micro F1 | exact state on 99 frames with gold update |
|---|---:|---:|---:|---:|
| reset | 18.58% | 21.97% | 36.33% | 13.13% |
| append/union | 31.70% | 49.98% | 46.64% | 0.00% |
| RefPyDST overwrite | 38.51% | 57.08% | 53.21% | 23.23% |

165 gold updates, 539 adds, zero deletes. With known gold changes, roundtrip 1044/1044 is a reducer correctness check, not a semantic result. Six toy assertions (update, preservation, delete, missing delete, no-op, idempotence) passed separately; real deletion accuracy not measured. No copy from system utterances or implicit inference is implemented. The gold-acts oracle is not an upper bound; unsupported act types simply remain unmodeled.

**CaRB**: 641 dev sentences for training, 634 test, no overlapping sentence. Project gold relation phrases to exactly one contiguous source span when possible. Results for 585 dev and 586 test sentences with at least one such span. Only 1010/2120 distinct test relation strings per sentence are unambiguously literal, so the target is incomplete (not full semantic extraction).

| Method | test relation-token P | R | F1 | exact tag sequence |
|---|---:|---:|---:|---:|
| word-majority | 68.52% | 35.20% | 46.51% | 7.85% |
| contextual logistic regression | 75.15% | 46.95% | 57.79% | 16.72% |

On 302 test sentences containing and/or/but, token F1 is 43.55% vs 55.46%. This subset is a lexical proxy, not gold coordination labels. No model inference for OpenIE6, SRL or ReqLens was executed. This is not comparable with published full OpenIE tuple F1.

## Files
- run_pilot.py, run_predicates.py: implemented and executed here
- fetch_inputs.py: prepared repeatable data acquisition, pinned upstream blobs
- results.json, predicate_results.json: measured results (aggregate)
- RI2_PROTOCOL.md: follow-on experimental specification
