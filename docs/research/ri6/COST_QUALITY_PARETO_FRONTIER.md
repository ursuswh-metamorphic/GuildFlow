# Within-task cost comparisons

No new hosted inference, paid resource or GPU. Free journal inspection found four consecutive 429 records for the missing Gemini digest and no independent recovery signal. One refusal is enough to stop. No key rotation, changes to billing, quota probes by generation or unreported retries. Historical 30/40 status stands. No current rate limit or bill inferred.

| Probe | Measured inputs | Measured wall time | Comparison |
|---|---:|---:|---|
| MiniLM joint/operation/factor heads shared | 3334 unique dev tokens + 6918 additional evaluation tokens | 3.344 + 2.939 s encoding, 1.095 s head fit and prediction | Six decoders share vectors. Same-model agreement is not independent. |
| Temporal retrieval | 20168 local tokens | 14.099 s encoding | Equal join and graph retrieval. |
| Full item ranking | 28747 tokens | 29.051 s encoding, 4.877 s training and scoring | Only 12 of 94 predicted targets available. |
| Diversity intervention | 24495 unique tokens | 8.991 s encoding | Auxiliary head fits and predictions recorded in [trace](neural_refined.json) once per paired arm. |
| NLI legacy and new controls | 4591 tokens | 3.948 s | 128 unique pairs. |
| NLI after critic | 1376 tokens | 1.391 s | Better harm rejection with six additional lost controls. |
| Local Qwen joint | 2280 tokens | 17.106 s | 5/18 paired labels. |
| Count then intent | 3480 tokens | 25.254 s | 2/18. |
| Intent then count | 3480 tokens | 25.953 s | 3/18. |

Unpadded input tokens, no provider-equivalent price. Single CPU runs, model loading excluded. Vector reuse is per process. Do not add workloads with overlapping archives to estimate per-conversation costs. No end-to-end SLA or CU qualification.

Joint dominated the two-stage Qwen controls on this narrow sample. On ten paired archival contexts N1 kept ten and rejected ten. N7 at .2 did likewise but touched all three archived batches (4370 tokens). Lowering the margin to .001 touched two batches (2944 tokens), lost three useful edits and admitted a bad change. Those are full-batch replay costs, not a forecast of actual repacking. No measured option satisfies every utility and safety constraint. [Batch accounting](nh_results.json).
