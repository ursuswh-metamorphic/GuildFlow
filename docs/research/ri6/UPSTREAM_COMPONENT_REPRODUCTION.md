# Upstream component reproduction · neural-symbolic round

[Probe](nr_probe.py) and [raw results](nr_observations.json). These are five **upstream component executions**. No new end-to-end model accuracy, training, external inference, simulator, GPU or participant action. The fixtures are authored, synthetic and previously consumed.

## What was executed

| Exact source | Input and observed behavior |
|---|---|
| [ReqLens extraction](https://github.com/pld4kor-dot/ReqLens/blob/17630ea3150a86c1183346611564095254d5c346/ReqLens/src/reqlens/agents/extraction_agent.py) and [evidence](https://github.com/pld4kor-dot/ReqLens/blob/17630ea3150a86c1183346611564095254d5c346/ReqLens/src/reqlens/agents/evidence_agent.py) | Replayed _deduplicate and _retrieve_evidence_spans with three candidates and a stub index. Case and edge whitespace dedup kept Ada and Ren, dropping Lin's identical request. A direct hit for Ada suppressed fallback for a missing second span. Both completely absent lookups returned fallback. |
| [OpenIE6 data.py](https://github.com/dair-iitd/openie6/blob/1abe90eb417e60c3a91d591902c84c0a46769710/data.py) | coords_to_sentences and four helpers on oracle conjunction offsets. And and or returned the same two sentences. Both nor and ampersand returned no sentences. Extraction outputs match the full [RI-5 object](../ri5/extraction/upstream.json). |
| [SOM-DST data_utils.py](https://github.com/clovaai/som-dst/blob/bda5a915ddb411c597d49a020398b33f296eb0c1/utils/data_utils.py) staged as som.py | make_turn_label then postprocessing using op code 4 with lossless symbol tokenizer. 768/768 exact oracle transitions. 25,263 carry, 1,092 update and 180 delete labels. An injected literal [EOS] yielded an empty value. |
| [RefPyDST dialogue_state.py](https://github.com/jlab-nlp/RefPyDST/blob/c9b7bdac3e66677ab0db37f0d4eae60870f3d363/src/refpydst/utils/dialogue_state.py) staged as ref.py | compute_delta then update_dialogue_state. Same 768/768. 1,272 writes across 26,535 previous/current union slots. An injected literal [DELETE] removed a slot. The sentinel behavior corroborates [RI-2](../ri2/dst/observations.json). |
| [FnCTOD schema2function.py](https://github.com/facebookresearch/FnCTOD/blob/243fa2f6850d1bbeabcedff75bcbb80ba8a5acfa/src/sgd/schema2function.py) staged as fn.py | Two-intent synthetic service. First required item only. Second needed item and revision. Conversion retained only item globally. Both categorical properties mix numeric or boolean types with string enums. Time was assigned a nonstandard type. No model invocation. |

Each previous/current pair is supplied by [snapshots](dst_ref.py) on [six streams](bench.py), with flattened revision, deadline, active flag, nonempty dependency and speaker-specific positions. Sorting the **union** supplies the target inventory, including new IDs. This is an oracle round trip. It says nothing about generating IDs, discovering changed slots or recovering from a bad prediction. Sparse patch payloads address 4.79% of union slots in this fixture. That is not an API token saving. The six translated streams share just two scenarios.

## Reproduction instructions

From docs/research/ri6, use Python 3.12.2 with dictdiffer 0.9.0 and scikit-learn 1.6.1 (the latter imported by the old helper). Keep source outside Git. Stage exact files linked above in two directories. In EXTRACT retain openie6/data.py and ReqLens/ReqLens/src/reqlens/agents/{extraction_agent,evidence_agent}.py. In DST use som.py, ref.py and fn.py. The latter three were fetched from raw GitHub at these pins. The first three came from the RI-5 staging worktree. No distribution rights for weights or upstream code are inferred. Keep GPL and noncommercial dependencies outside product paths.

Run python -X utf8 -B nr_probe.py EXTRACT DST in a disposable checkout to regenerate nr_observations.json. The probe uses [reviewed RI-2 helper](../ri2/semantic/components.py) plus selected upstream definitions under SHA-256 checks after line-ending normalization. No generated Python is parsed or executed. The FnCTOD object is only inspected. Success was measured by comparison against saved RI-5 output, the snapshots and the schema fields. Preserve operation identity separately from literal values and perform authorization and version checks outside the neural generator.

[ProMediate upstream control replay](np_mediation.md) exercised timing and option routing with fixed decisions. No new mediator inference.
