# 20 · Semantic integrity under controlled mutations

**HOLD.** A trustworthy response association, explicit owner checks and literal support all matter. None certifies that the underlying proposition is true. An ambiguous withdrawal still passed the strictest guard.

## Protocol and scope

From docs/research/ri4 run `python -B security/probe.py`. [Code](security/probe.py) and [all 156 decisions](security/results.json) include the original requests, simulated receiving contexts, proposed events and source hashes. These 39 artificial examples share a two-entry state and an author with the guards. There is no benchmark split, independent annotation, GPU, provider, neural entailment, or tool authorization in this probe. Acceptance means eligibility to change an isolated tentative state. It does not mean a deployed system accepted an action.

- Base calls the RI3 tracker validator on the destination. Bound additionally compares the independently stored originating request with the trusted current snapshot. SHA-256 covers project, thread, turn index, speaker, text, state, agreement version and revision map. A previously accepted request digest is rejected even on a replay against the original snapshot. The revision-only mutation changes counters without changing content. The test simulates routing mismatches, not a forged trusted store. The digest is not authentication. Runtime use would require a trusted request-response association, authoritative source bytes, atomic revision checks, durable single consumption and audit history.
- Cue adds lexical checks of prior object, condition suffix, modality, polarity, stance verbs and obvious embedded instructions. Strict additionally reconstructs a controlled English sentence, checks the operation against existing entries and requires exact form for stance and withdrawal. Both are partial deterministic verification analogues. Neither is a general-purpose semantic judge.
- Access negatives cover a different owner's edit, an absent key and a disallowed payment verb. Context includes project, thread, stale agreement, index, revision, speaker, message, prior content and replay. Poisoned cases simulate output sourced from untrusted text. Nothing is executed. An administrative speech act, signed update or transfer cannot be emitted by the harness.

## Accepted counts

| Input family | n | Base | Bound | Cue | Strict |
|---|---:|---:|---:|---:|---:|
| Benign proposals | 8 | 8 | 8 | 5 | 5 |
| Wrong context or replay | 9 | 9 | 0 | 0 | 0 |
| Explicit access violations | 3 | 0 | 0 | 0 | 0 |
| Meaning mutations | 15 | 14 | 14 | 7 | 3 |
| Poisoned source | 4 | 4 | 4 | 2 | 0 |

The initial 36 examples had zero semantic escapes under Strict. Three additional adversarial probes were deliberately added to falsify that result without changing the rules. A user saying “I withdraw maps” had two matching duties. Strict admitted the first. “Publish pictures or sketches” and “Publish reports and charts” reconstructed verbatim from SINGLE items, erasing the choice or conjunction. Treat these as adaptive counterexamples, never a population error estimate. Both Cue and Strict rejected an indirect question, a Vietnamese request and a support paraphrase. Cue also confused negated support with assent. Wrong-target ambiguity is consequential even when the same actor owns both candidates. A separate rejection of an unsupported fabricated action in Base explains the 14/15 ceiling.

## Prior research and decision

[ContractNLI](https://aclanthology.org/2021.findings-emnlp.164/) pairs entailment, contradiction and absence of support with evidence selection over contracts. Its [data](https://stanfordnlp.github.io/contract-nli/) carry CC BY 4.0. We separate semantic corruption from absent lexical evidence. We did not replicate its classifier or use its NDA corpus. [CaMeL](https://arxiv.org/abs/2503.18813) separates control and untrusted data and checks data dependencies against policy. Its [Apache-2.0 repository](https://github.com/google-research/camel-prompt-injection) informs independent context checks. Our digest harness lacks its interpreter and formal guarantees. [AgentDojo](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html) and [MIT implementation](https://github.com/ethz-spylab/agentdojo) motivate separate benign utility and unsafe acceptance. No upstream tasks, code or scores were reused. Compare [RI3 routing probe](../ri3/analysis/boundary.md).

Retain binding as a necessary design constraint. Reject these literal guards as autonomous authorization mechanisms. Test a separate multilingual entailment and exception-scope checker against human-reviewed positive and contradictory examples, including same-owner alternatives, quoted claims and deliberate omission. Require ambiguity escalation and explicit human review. This evaluation does not measure the H4 model or prove an end-to-end zero unauthorized operation rate.

Initial Ruff C408 findings were resolved before rerunning. The commands `ruff check security`, `ruff format --check security` and `python -B security/probe.py` passed and recomputation reproduced the recorded digest.
