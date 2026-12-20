# Neural DST · what can the decoder express?

**Diagnostic before interpretation of neural scores.** An accurate classifier can still omit a valid edit if the inferred reference cannot be represented. I expected that requiring a singleton actor position in both training and inference would improve this. It did not.

I inspected SOM-DST make_turn_label, RefPyDST compute_delta and FnCTOD schema2function at the versions in the [reproduction ledger](UPSTREAM_COMPONENT_REPRODUCTION.md). [Earlier SGD roundtrips](../ri2/dst/README.md) lost multi-valued slots and exposed sentinel collisions. SOM-DST motivates operation-specific generation, RefPyDST motivates reference-aware deltas and FnCTOD motivates routing to a typed interface. Here [neural_patch.py](neural_patch.py) predicts joint code, separate heads, or operation-conditioned exemplars over a multilingual encoder. These are adaptations. The reference binder resolves span offsets or pointers, while the reducer applies a transactionally isolated draft. No model output runs as a program. That separation cannot make an unsupported claim true.

## Controlled oracle substitution

Run python -B nd_oracle.py from this folder, with the same CPU environment as the neural heads. [Per-turn output](nd_oracle.json). For every actionable turn supply its gold event sequence and preceding gold snapshot. Encode labels with the training template and compare decoded events and resulting state to the fixture oracle. Use only the last prior cancellation and current actor positions. Replay with singleton-only positive positions. A third diagnostic enumerates whether a vocabulary containing all prior record IDs plus current explicit spans and dates could address the labeled arguments. This last column does not execute a patch or select the right target.

| Stream | Direct exact | Indirect exact | Indirect singleton | Extended addressability |
|---|---:|---:|---:|---:|
| EN |40/40|16/38|16/38|38/38|
| VI |73/73|7/19|7/19|19/19|
| Mixed |46/46|10/37|10/37|37/37|

The supplied training encoder and binder fail 61/94 indirect turns even with correct labels. This is a roundtrip test, not the maximum possible over alternative encodings. Compare an actor-scoped, revision-qualified neural pointer over all authorized items against this restricted vocabulary. An operation-only gain cannot repair this information loss. These consumed scripts are synthetic, one per language, with no independent human judgment.

## Injected faults

Eight manually provided code sequences test the narrow reducer boundary. Unauthorized cancellation, invalid calendar date and a good edit followed by an unknown operation leave state unchanged. Nested list as pointer raises TypeError. Four unsafe cases change advisory state: a report about Dan is attributed to Bea, a first-person I points at a real requirement I instead of B, a nonmember stance passes without a membership layer, and NOOP plus CONFIRM passes as one list. They are challenges to the adapter contract, not observed neural error rates. Require an authenticated actor envelope, tagged exclusive patch schema, scalar type validation and trusted revision preconditions before reduction. The report and pronoun cases require independent semantic evidence. Keep HOLD.
