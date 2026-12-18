# 03 · Replication boundaries

Replayed RI-2 from its original directory without regenerating files. Nine tests including rescoring saved trajectories and three dataset checks passed. This verifies artifacts, not bit-exact regeneration of RI-2 neural runs. The prior [pilot](../ri2/pilot-replay.json) and [AD6 replay](../ri2/baseline.json) remain intact.

Two further source-level runs are distinct from architectural analogies. [Propositionizer](analysis/atom.json) ran all ten English dev turns on CPU with the published FLAN model. [RefPyDST](analysis/memory_results.json) ran its actual pinned diversity method on synthetic neighbors. See [setup](analysis/atom.md) and [distance conversion](analysis/MEMORY_REVIEW.md). No OpenIE6 neural checkpoint, ReqLens Azure system, original Claimify pipeline, SOM training, Codex inference or FnCTOD model was reproduced here. RI-2 documents their respective dependency, access and evaluation constraints.

Across English dev, the propositionizer emitted ten parseable arrays. An agent audit classified eight as preserved, one shifted and one invented. It kept two condition strings yet missed independent coordinated duties. This motivates testing intent before decomposition. Its task lacks event IDs and stance. Do not compare its JSON parse rate to event F1. No claim of exact replication of any paper's end-to-end result.
