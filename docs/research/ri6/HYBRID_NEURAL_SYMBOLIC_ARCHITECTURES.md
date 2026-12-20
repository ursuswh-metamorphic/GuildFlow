# Hybrid neural-symbolic architectures · verification subexperiment

All arms share [D5.2 Helium direct structured predictions](../ri5/causal.json) on ten contexts also present in [D5.3](../ri5/verification.json). Direct generation used the full available speaker prefix plus current memory. Six natural predictions are passive and four are edits. Each has one locally injected harmful substitution. This comparison conditions on the overlap with available readings and synthetic faults. It does not measure end-to-end natural error prevalence. The comparison is experimental and post hoc.

[Source join](archive.py) validates both archives and matches the current speech. Only the D5.3 base result enters this comparison. No lexical verifier or alias table is used. [Policy replay](nh_compare.py) consumes the [intersection](intersection.json) and [local NLI probabilities](nv_scores.json). Original IDs and candidate labels only join or score records. All 20 already satisfy the structural guard. The independent reading has a literal witness and matching event. Only N1 and branches consulting that reading require it. Model output is inert.

|Arm|Retained /10|Edits /4|Harms /10|Verifier rows|Distinct contexts|Whole verification batches|
|---|---:|---:|---:|---:|---:|---:|
|N0 direct plus guard|10|4|10|0|0|0|
|N1 blind reconstruction|10|4|0|20|10|3|
|N5 local NLI|7|1|1|0|0|0|
|N6 intersection|7|1|0|20|10|3|
|N7 margin .001|7|1|1|2|2|2|
|N7 margin .01|8|2|0|10|8|3|
|N7 margin .2|10|4|0|14|10|3|

N0 counts survival **after injecting** bad events. Helium did not generate those ten substitutions. N1 adapts ReqLens span support by reconstruction from history without showing the candidate. The verifier is another call to the same model family. N5 uses English neural entailment on current text alone, demanding at least .5 entailment for changes. N6 requires both. N7 uses local NLI unless the absolute entailment difference between candidate and alternate target is below the indicated margin, then delegates to N1. Passive events do not request NLI. This intentionally tests only the verification portion of N6 and N7. No graph, extraction-order or new inference claim. Two-target ranking cannot ensure either hypothesis is grounded. Margins are uncalibrated.

The [complete exploratory sweep](nh_results.json) reports eligibility, routed contexts and the cost of retaining whole historical successful verifier batches, including unrelated records. Three batches took 15.39 s and 4370 tokens. Two took 11.859 s and 2944 tokens. These are conditional reuse costs under fixed original batching, excluding the common extraction run, NLI work, the failed fourth call and spacing. They are not fresh latency or a prediction for repacked inputs. No paid calls. Even when .2 routes fewer proposals, every batch is needed and local inference adds work. The critic should test whether a high-confidence wrong target bypasses uncertainty routing on a separately annotated corpus. No candidate qualification.

Replay with python -B nh_compare.py from ri6. Costs and predictions are read locally. Auxiliary packages and source hashes for the original NLI run are described in [entailment](SEMANTIC_ENTAILMENT_EXPERIMENTS.md).

## Candidate coverage

N0, N1, N5, N6 and N7 above share verifier inputs only. N1 adapts evidence-linked verification with a separate reading by the same family. N5 uses an independent neural model. N6 tests intersection and N7 tests selective routing. Neither implements a complete production pipeline or adaptive retrieval.

N2 has [local decomposition and order controls](NEURAL_EXTRACTION_EXPERIMENTS.md). The requested Gemini atomic generation remains unmeasured. N3 uses [typed patch predictors](neural_patch.py) with frozen multilingual MiniLM, mask mean pooling and L2 normalization. Fit on 384 dev turns. A joint head predicts the complete program. An operation-first arm restricts cosine retrieval to predicted operation sequences. A factorized arm separates operations, pointers and values. These heads see current text. The simulator binds structural slots to available items. Explicit IDs and dates supply literal spans only. N4 tests [revision-aware retrieval](TEMPORAL_SEMANTIC_MEMORY.md) and [learned pointers](neural_rank.py) on oracle and predicted histories separately. No retrieved correction is credited to N3.

The [long comparison](MATCHED_BENCHMARK_RESULTS.md) compares decoders, not eight complete Gemini systems. A future matched run must freeze one shared causal input stream, compare N0–N7 on those same rows, include upstream costs and score downstream state after errors.
