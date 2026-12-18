# Dialogue state tracking · component reproduction

All inputs are public. No weights, paid resources, model-generated programs or provider calls. The three repositories were cloned at the revisions below. CPython 3.12.2, Windows CPU, isolated uv venv, dictdiffer 0.9.0 from a wheel. Neural dependencies were inspected but not installed. The probe selects inspected functions from source after verifying SHA-256 and normalizing CRLF. No model output or dialogue text is executed. See [measured output](observations.json) and [script](probe.py).

## Methods and original evidence

- [SOM-DST, Kim et al.](https://aclanthology.org/2020.acl-main.53.pdf) uses contextual encoding over previous memory and dialogue, predicts a per-slot operation and generates values only for slots requiring updates. The four-operation mapping includes carryover, delete, dontcare and update. The authors report MultiWOZ 2.0/2.1 joint goal accuracy of 51.72/53.01%. [Code](https://github.com/clovaai/som-dst/tree/bda5a915ddb411c597d49a020398b33f296eb0c1) specifies Python 3.6, a Torch 1.3 prerelease, pytorch-transformers 1.0.0 and BERT weights. No matching stack or checkpoint here. Tested make_turn_label and postprocessing with op code 4, a lossless symbol adapter in place of WordPiece, no gold_gen override. No prediction head was run.
- [RefPyDST, King and Flanigan](https://aclanthology.org/2023.findings-acl.344.pdf) selects diverse demonstrations by retrieval and expresses changes and references in Python. Table 1 shows 49.6/62.3% JGA with 5% training dialogues on MultiWOZ 2.1/2.4 and 52.0/65.2% at full data. [Code](https://github.com/jlab-nlp/RefPyDST/tree/c9b7bdac3e66677ab0db37f0d4eae60870f3d363) expects Python 3.9, Torch 1.12, sentence-transformers and Codex access. Only compute_delta and update_dialogue_state were exercised with the pinned diff library. Never wire the upstream Python completion parser into GuildFlow. It executes statements at src/refpydst/prompt_formats/python/completion_parser.py line 165.
- [FnCTOD](https://aclanthology.org/2024.acl-long.471.pdf) turns domain specifications into functions and represents state via arguments emitted alongside assistant text. Table 2 reports GPT-4 zero-shot domain macro JGA 62.59% and overall JGA 38.71% on the MultiWOZ benchmark. [Code](https://github.com/facebookresearch/FnCTOD/tree/243fa2f6850d1bbeabcedff75bcbb80ba8a5acfa) targets Python 3.8–3.11 with accelerate, bitsandbytes, PEFT, optional LLM API or local model. Only the SGD schema2function conversion was exercised. The repository is CC BY-NC 4.0. Keep it isolated from commercial software pending license review. Do not redistribute upstream code or weights.

## Replay commands

Use a new scratch folder. Clone the three linked repositories under som-dst, RefPyDST, FnCTOD and check out the linked commit in each. Download schema.json, dialogues_010.json and dialogues_011.json there from [SGD test, revision e852981](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue/tree/e852981ae34990f4358979625854259302feaa78/test) (CC BY-SA 4.0). The script refuses mismatched inputs. In the measured checkout scratch was test-results under the Git worktree root.

```powershell
uv venv --python 3.12 test-results/.venv
uv pip install --python test-results/.venv/Scripts/python.exe --only-binary :all: dictdiffer==0.9.0
test-results/.venv/Scripts/python.exe docs/research/ri2/dst/probe.py test-results
```

## Component results and limits

SGD test shards 010 and 011 were already exposed by the ZIP. They are diagnostics only. Per-service gold-to-gold transitions from 179 dialogues and 1,044 user frames round-trip in both RefPyDST and SOM-DST 1,044 times. Only the first value per slot is kept, collapsing **368 multi-valued observations**. The 6,336 carryovers, 648 updates (including additions), two dontcare and zero deletes count all service slots. These are operation labels derived from gold. They cannot establish language understanding, match a full-set pilot metric, or demonstrate delete quality. An exhaustive 16×16 grid of prior/current two-slot synthetic states (absent, two ordinary strings or dontcare per slot) reconstructed all 256 pairs in each method, including 96 delete operations across the grid.

A negative control treated reserved strings as literal user data. RefPyDST removed a slot on literal [DELETE]. SOM-DST dropped literal none, decoded [EOS] as empty and changed spacing or WordPiece syntax. This tests a component interface with the identity adapter. These results are not a claim about the full tokenizers. Use separate tagged operations and string fields.

FnCTOD converted 21 services and 160 slots. Twelve properties paired a boolean/integer type with exclusively string enum members and two used a nonstandard time type. Sixteen services had at least one intent whose required set differed from the emitted first-intent set. These are structural observations, not an evaluation of the model’s responses. Treat schema text as a prompt aid only. Build a separate strict validator per operation.

## Cross-review of extraction and benchmark choices

A grammatical predicate or proposition may be a quote, a rejected alternative or one component of an inseparable bundle. A surface-matching detector can over-split a shared condition, then manufacture agreement when its output is keyed by object alone. Score scoped speaker, subject, polarity, modality and condition jointly with one-to-one matching. Never silently select the first entity of a plural request. Track per-speaker dissent separately from withdrawal, forbid cross-project references and abstain on equally plausible antecedents. Evaluate corrections under reordered speakers and distractors, use minimal pairs changing only the speaker or negation, and report gold-delta and predicted-delta results separately. Synthetic labels authored with the grammar cannot validate generalization. None of the reducer diagnostics qualifies a production candidate.
