# RI-5 · Independent critic record

G reviewed the methods and independently recomputed M2 statistics. This review does not establish human annotation agreement. It involved no test labels.

## Before implementation

* A and integration hypothesis — the output cap could explain operation collapse. G objected that truncating a suffix cannot alone explain an incorrect first operation. Count cap contacts, invalid parses and initial operations independently. Distinguish repeated prompt hashes. RI3 model.py strips trailing padding, records no stop reason, includes the prefill in raw text and rejects over-budget inputs. Even 240 logged tokens need not prove truncation. Named string substitution with an opening bracket prefill is an incomplete control. Require paired decoding experiments before attributing results to NF4 or model capacity.
* B and M2 hypothesis — specialized lexical components might separate operations. G requested identical current-text access, project exclusion, fixed macro support and multilabel scoring. Counterexamples include negative instructions, quoted text, implicit edits, absent targets and a third party's dissent. Protocol 07 fixes seven labels, zero support handling and nested prefixes. Joint state and oracle diagnostics must stay separate.

## Independent round one check

Run python -B independent_m2.py from this directory with assertions enabled. The script joins raw predictions by project and turn against dev and validation labels, checks cardinality and legal labels and uses set intersections to verify per-class precision, recall, F1, support, macro scores and exact match. All 50 reports agreed to 1e-10. No reuse of sklearn or operations.py. Generation itself was outside this audit.

| Arm | Dev macro F1 | Dev exact /384 | Validation macro F1 | Validation exact /384 |
|---|---:|---:|---:|---:|
| Constant ADD | .06272 | 108 | .06585 | 115 |
| Majority | .06272 | 108 | .06585 | 115 |
| Nearest | .68158 | 232 | .36087 | 150 |
| First cue | .73740 | 288 | .26430 | 141 |
| All cues | .75346 | 288 | .30394 | 128 |

The ranking reverses. Leave-project-out development and full-dev fitting differ in training size and language coverage. Replacing digit runs with a placeholder leaves just 41 distinct development texts and 45 validation texts. Even these counts do not remove paraphrases. Prefixes reuse turns. Avoid row-level confidence intervals and claims of measured long-context reasoning.

## Challenge before the next intervention

All 128 stage validation turns mention backdrop. Substring drop triggers REVOKE on all 128 with all cues, versus 12 true. Boundary changes after this discovery are validation-informed. Freeze general phrase rules on development and reserve new unseen domains for confirmation. No domain blacklist. Compare suppression of nested matches separately from quote handling. Count abstention as wrong unconditionally and publish coverage. Never suppress every negated imperative. The first studio obligation is ADD with negative polarity. A speaker can explicitly support one clause while rejecting another, so do not collapse all co-occurring accept and reject cues. Pair quoted imperatives with speaker commands outside quotes and include reported speech without quotation marks. Test out-of-vocabulary input because nearest returns the first row on an all-zero similarity tie. Check for class ties before claiming deterministic majority from set iteration.

## Decision

Reject a winner selected on these scores. A three-project synthetic pilot cannot validate production or justify pruning memory, model families or named operations. Require fresh dialogue families and blind adjudication. Require actual model-paired evidence before interpreting specialist controls as architecture performance.
