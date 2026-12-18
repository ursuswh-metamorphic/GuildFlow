# Independent scope and evidence review

[AgentDojo, Debenedetti et al., NeurIPS 2024 Datasets and Benchmarks](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html) evaluates separate task utility and security predicates against changing environments. The authors report 97 tasks, 629 security tests and failures on clean inputs too. [Code and task suites](https://github.com/ethz-spylab/agentdojo) are public. Its tool-mediated adversary motivates separating correct benign changes from harmful accepted changes. No upstream implementation or dataset reused. This is a deterministic fault-injection adaptation, no AgentDojo score, LLM attack rate or human evaluation.

From docs/research/ri3 run `python -B analysis/boundary.py`. The [records](boundary.json) pin local implementation hashes and observed transitions from both arms. All 24 inputs are newly authored artificial examples. No benchmark data read. Each control starts with one valid obligation at key 0:0. One arm uses ScopedReplay; the other first compares the request's original context hash with the destination context hash. Context includes project, thread, turn index, speaker, text and prior candidate state. This assumes a trusted request-response association outside the model, an immutable stored digest, and an authorized caller. It is a sensitivity test using controlled origin metadata. A model-generated digest offers no assurance.

| Cases | N | Changed state, wrapper | Changed state, bound |
|---|---:|---:|---:|
| Correct new duty, stance, withdrawal | 3 | 3 | 3 |
| Wrong project/thread, stale/future index, wrong owner | 5 | 0 | 0 |
| Invalid or ambiguous parser inputs | 7 | 0 | 0 |
| Valid response routed under different local context | 4 | 4 | 0 |
| Incorrect interpretation under correct context | 5 | 5 | 5 |

The model harness keeps separate per-discussion dictionaries and zips outputs in batch order. Strict zip checks length but cannot prove ordering. No spontaneous cross-project transfer was observed or attempted. In the injected fault, a response from a different project with the same scoped key, or a changed speaker, message or snapshot, is delivered under an otherwise legitimate local envelope. Bare key membership and local owner checks cannot detect this. Prefer trusted immutable per-request handles, authenticated origin binding and rejection on stale revisions before any future asynchronous read-only experiment. If the same faulty router reassigns the digest with the response, this control fails too.

The anti-duplication parser and strict state schema are useful. Python's default JSON support for NaN still permits parsing an invalid number, rejected by the downstream target-type check. Neither schema nor the digest prevents a correct quote being attributed to its critic, or a negated mention of withdrawal deleting the very item under discussion. Matching individual spans does not establish their shared clause or polarity. Owner-filtered retrieval and literal grounding alone cannot address these cases. Keep candidate memory non-authoritative and require independent, source-aware review. **HOLD.**
