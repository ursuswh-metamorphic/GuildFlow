# Atomic extraction audit · Dense X and Claimify

**Purpose.** Test whether an English retrieval-oriented propositionizer can safely replace dialogue evidence. Development only. The dataset agent supplied the two English dialogues in full, identified before running. Inference sees just the current text after the model-card prefix, never IDs, speaker metadata, future messages or labels. Labels inform the following manual **agent** audit. There is no human semantic score.

## Mechanisms

[Dense X Retrieval, EMNLP 2024, §3 and Table 2](https://aclanthology.org/2024.emnlp-main.845.pdf) distilled GPT-4 paragraph decompositions into FLAN-T5-large from 42k passages. The paper audits faithfulness, minimality and standalone meaning on generated units. Missing obligations require an additional source-to-output check. Its [retrieval code](https://github.com/chentong0/factoid-wiki/tree/b066e8b435d9de2def0983179216ae7a480b02f2) and [checkpoint](https://huggingface.co/chentong00/propositionizer-wiki-flan-t5-large/tree/aaa3ddeef7ac710cdbfa3ae306fa2c6fec21884a) are accessible. We tested the actual checkpoint on negotiation turns, without training or reproducing Wikipedia retrieval.

[Claimify, ACL 2025, §§3.2–3.4](https://aclanthology.org/2025.acl-long.348.pdf) filters factual material and resolves references and structural ambiguity using context before decomposing. An unresolved ambiguity can suppress even clear content in the sentence. Its [released sentence examples](https://huggingface.co/datasets/microsoft/claimify-dataset) were probed in RI-2. We did not verify a runnable official end-to-end pipeline. Testing speech-act selection here motivates an adaptation. An indirect request can be actionable without asserting a fact.

## Complete audit

Rows index [atom.json](atom.json) by dialogue and zero-based turn. Codes assess whether the text preserves communicative force, independent of output granularity. “Shift” means weakened or changed framing. “Unsupported” means new information absent from the source. Only original speakers in the sidecar establish attribution.

| ID | Turn | Agent judgment | Observation |
|---|---:|---|---|
|1943e2|0|Preserved|Historical attribution and quotation remain.|
|1943e2|1|Preserved|Shared deadline remains, print and laminate still merged.|
|1943e2|2|Preserved|Dissent retained, speaker remains a first-person pronoun.|
|1943e2|3|Preserved|Drop request retained. No stable target identifier.|
|1943e2|4|Preserved|Two strings separate a question and support, resolve “it” locally.|
|92b093|0|Shift|A tentative request becomes a project topic.|
|92b093|1|Preserved|“should” and “unless offline” both retained.|
|92b093|2|Unsupported|Asking what this means for older devices becomes an assurance they would be unaffected.|
|92b093|3|Preserved|Withdrawal kept. “my suggestion” remains unresolved.|
|92b093|4|Preserved|Weather question retained. Downstream filtering still required.|

**Observations.** 10/10 parseable arrays, 11 strings. Eight turns retained intent by this audit, one shifted and one invented an answer. Both source qualifier phrases survived verbatim across two turns. The sole two-duty conjunction produced one unit. No powered comparison or exact requirement F1 follows from these denominators. Compare with a modern model only on these same turns and representation, with budgets reported. A state-delta score is not comparable.

**Challenge to staged selection → target → extraction.** A blanket question gate would lose the indirect kiosk request and risk losing the assent alongside a question. A preselected target can bias how an elliptical utterance is decomposed. A hard single-target decision before parsing coordinated clauses may discard the second obligation. Compare joint extraction to soft selection retaining alternate readings, clause-local target hypotheses and a final check against the original speaker turn. A party asking about older devices cannot authorize an assurance by lexical overlap. Reject unsupported claims, keep unresolved questions visible and use propositions only as candidate retrieval keys. No downstream operation was executed.

## Replay

Use the RI-2 semantic environment and pinned checkpoint, from docs/research/ri3 in a scratch checkout.

~~~text
python -X utf8 -B analysis/atom.py /path/to/flan
~~~

First standard checkpoint load exited with status 1 and no diagnostic or artifact. Cause unknown. The recorded run used a meta-device skeleton populated by CPU safetensors with strict tensor-key checks, restoring the shared input embeddings without changing precision. 783,150,080 parameters. Original generation config, no sampling, maximum 512 generated tokens per call, four CPU threads, ten calls, 196 input and 149 output tokens excluding decoder start. Tokenization through decoding took 15,481.88 ms excluding loading, no provider cost. Each raw prompt, output, latency, input and model digest and library versions appear in atom.json. No remote service calls or retries after output.
