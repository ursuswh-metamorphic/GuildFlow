# Research inspection — 9 December 2026

The production integration is independently implemented. Neither upstream application, its runtime agent framework, simulated participants, prompts, nor dependency tree is vendored into GuildFlow. The isolated research clones live outside this repository. [Inspection inventory and executable offline smoke results](upstream-inspection.json) records source hashes and symbols; an AST inventory is not a claim that every line was manually audited.

| Research source | Exact inspected commit | License file |
|---|---|---|
| [ReqLens](https://github.com/pld4kor-dot/ReqLens) | `17630ea3150a86c1183346611564095254d5c346` | MIT, copyright 2026 pld4kor-dot |
| [ProMediate-Eval](https://github.com/microsoft/ProMediate-Eval) | `6b4b857d1304a9f18ef100511d53f9694762f597` | LICENSE and LICENSE.txt: MIT, Microsoft Corporation; setup classifiers inconsistently say Apache |

## ReqLens method mapping

Paths below are under `ReqLens/src/reqlens/` at the pinned commit. The named prompts are in `llm/prompts.py`; typed provider outputs are in `llm/schemas.py`. Its Azure-oriented client is not adopted. ReqLens's domain includes candidates, requirements, source spans, assessments, review statuses, quality findings, conflicts, trace links and graph edges.

| Responsibility / exact symbol in `agents/` | Input → structured output / prompt | Mechanism and limitation | GuildFlow adaptation |
|---|---|---|---|
| `extraction_agent.ExtractionAgent._do_extraction` | Source spans → `RequirementExtractionOutput` / `EXTRACTION_SYSTEM_V1` | Token batches; candidate statement, kind, span IDs, stakeholder hypotheses, rationale/confidence. Lowercase exact-text dedup; failures can leave partial batches. | `intelligence/schemas.py`, `provider.py`: bounded atomic candidates with exact quotes/offsets; no silent partial success. |
| `evidence_agent.EvidenceAgent.assess_candidates` | Candidates + selected spans → `EvidenceAssessmentLLM` / `EVIDENCE_SYSTEM_V1` | Linked spans or top-five semantic retrieval; missing evidence becomes insufficient. Model-returned references need independent validation. | Separate grounding call plus deterministic project/source/span validation in `policy.py`. Supported is advisory, never accepted obligation. |
| `classification_agent.ClassificationAgent.classify` | Requirements → `ClassificationBatchOutput` / `CLASSIFICATION_SYSTEM_V1` | Model functional/non-functional classification and rationale; errors return an empty list. | Classification integrated into extraction schema; failed output fails the job. |
| `ambiguity_agent.AmbiguityAgent.analyse` | Requirements → `AmbiguityAnalysisOutput` / `AMBIGUITY_SYSTEM_V1` | Quality/severity/rewrite hypotheses. | Bounded uncertainty flags and clarification questions. No automatic rewriting of commitments. |
| `dependency_agent.DependencyAgent.detect_dependencies` | Requirement pairs → `DependencyAnalysisOutput` / `DEPENDENCY_SYSTEM_V1` | Up to 20 requirements use combinations; larger pools use embedding similarity ≥0.3/top 50, or first 50 pairs; batches of 10. This is candidate inference, not dependency proof. | Typed candidate relations kept separate from stored project links; project-local reference allowlist. |
| `consistency_agent.ConsistencyAgent.detect_conflicts` | Requirements → `ConsistencyAnalysisOutput` / `CONSISTENCY_SYSTEM_V1` | Model contradiction/duplicate findings; error-to-empty behavior can obscure incomplete analysis. | Explicit candidate `CONTRADICTS`/`DUPLICATES` relations and uncertainties; schema failure is visible. |
| `traceability_agent.TraceabilityAgent.build_trace_links` | Known requirement/source pairs → `TraceabilityOutput` / `TRACEABILITY_SYSTEM_V1` | Reuses source span IDs; fallback confidence 1.0 is too optimistic for this financial context. | Exact immutable snapshot citations and typed provenance. No confidence fallback or authorship/quality inference. |
| `elicitation_agent.ElicitationAgent.generate_questions` | Unresolved/quality findings → text lines / `ELICITATION_SYSTEM_V1` | Parses numbered lines with fallback questions. | Schema-bounded questions; no invented stakeholder responses. |
| `composer_agent.ComposerAgent.compose_srs` | Human-accepted requirements, graph/findings → `SRSOutput` / `COMPOSER_SYSTEM_V1` | Filters accepted review status; preserves open questions and conflict summaries. | Human-reviewed `ProposalCreate` draft, not an SRS, proposal vote or signature. Existing funded-state checks remain authoritative. |
| `impact_agent.ImpactAgent.analyse_impact` | Change, requirements, graph (first 100 edges) → `ImpactAnalysisOutput` / `IMPACT_SYSTEM_V1` | Impact inference is a model call; an empty error report is not a graph proof. | Independent deterministic bounded BFS with path witnesses and labelled inferred edges in `graph.py`. Cost/schedule/workload stay unknown. |

`services/requirement_service.py::promote_entailed_candidates` promotes entailed assessments to evidence-checked requirements with **pending** review. `services/review_service.py::submit_decision` separately records human review. GuildFlow deliberately does not equate either a model entailment judgement or source authentication with a signed obligation.

The ingestion/span pipeline, storage interfaces and graph/graph-ML source were structurally inventoried. We reuse source-span and typed-graph ideas, not upstream parsers, embeddings, GNN training, NetworkX persistence or document ingestion endpoints. The main pyproject has unpinned core dependencies (Azure/OpenAI client, pgvector, NetworkX, Celery/Redis, Streamlit/PyVis); optional Torch/PyG and Neo4j are unnecessary here. GuildFlow adds **no Python package dependency** for this slice.

`ReqLens_dataset_builder` is a separate PROMISE/PURE benchmark builder with document parsing and LLM-assisted data generation. It is not a source of human-reviewed GuildFlow truth or redistributable private project data. `ReqLens_evaluation` has baseline/ReqInOne/ReqLens adapters, normalization, LLM judges and separate tracks:

- `metrics/track1.py::compute_track1_unit_result`: unsupported acceptance UAR, hallucination rejection HRR, and legitimate rejection GRR. Missing fake decisions are penalized as accepted; missing gold decisions as rejected.
- `metrics/track2.py::compute_track2_unit_result`: contradiction/duplicate defect leakage. Unresolved judge verdicts count as leaked.

Offline smoke executed those two inspected metric bodies without importing entrypoints or installing upstream dependencies. Missing-fake fixture: UAR 1, HRR 0, GRR 0. One unresolved out of two defects: leakage 0.5. These are metric sanity checks, **not GuildFlow model scores**. Static inspection parsed 157 Python files; `scripts/export_demo_artifacts.py` has invalid UTF-8 and was not executed.

## ProMediate method mapping

| Pinned source | Actual mechanism | Adoption / rejection |
|---|---|---|
| `models/participant.py` | Participant/Mediator and simulated human-agent behavior | Authenticated GuildFlow users replace simulated production parties; no fabricated speech or decisions. |
| `models/social_mediator.py::SocialMediator.act/decide_when/decide_how/decide_when_and_how` | Separate when/how mode or combined mode; perception, emotional, cognitive and communication stimuli; thought generation/ranking and articulation | Adopt separate typed stages and explicit `NO_INTERVENTION`; neutral options, source IDs, cooldown and context revalidation. No hidden psychological judgement controls governance. |
| `models/generic_mediator.py::GenericMediator` | Prompt-based when/how and combined variants, thought creation and saliency recalibration | Method comparison informs evaluation; no production subclass reuse. |
| `models/naive_mediator.py::NaiveMediator` | Simple intervention/speech prompts | Static call/signature mismatch: `act(conversation,event)` calls `decide_when(conversation)`, while method requires three arguments. Do not blindly install/run. |
| `models/inner_thought_mediator.py::InnerThoughtMediator` | Thought generation/evaluation/articulation strategy | Deferred strategy, not multiple autonomous freelancer agents. |
| `models/conversation.py::Conversation/Event` | In-memory turn history, participant broadcast, model-derived `consensus_upgrade`; constructors can request embeddings | Persistent authenticated event sequence. Explicit human option decisions replace inferred consensus. No embedding calls on model construction. |
| `models/memory.py::MemoryStore.retrieve_top_k` and `utils/saliency.py` | Saliency-sorted threshold/top-k short/long-term memories | Bounded exact project context; no unscoped semantic memory or model tools. |
| `utils/prompts.py`, `utils/moderator_prompt.py`, case-specific prompt files | Negotiation, behaviour and consensus prompts | Research reference only. GuildFlow prompts are original and treat all context as untrusted data. |
| `multiparty_conversation_negotiate.py::run_conversation/load_prompts`, `cases/*.json`, `exp.sh` | Simulated case/persona runs with mode/model/strategy/frequency variants | Evaluation-only concepts; no simulated satisfaction or human approval claims. |
| `scripts/evaluation.py`, `scripts/behavior_evaluation.py` | Consensus-score changes, success threshold, intervention frequency, model-scored behavior dimensions | Separate intervention utility from explicit consensus accuracy. Upstream simulation scores are not product acceptance metrics. |

Static inspection parsed 27 Python files; `setup.py` is syntactically invalid at line 15. Its referenced PyPI readme and packaging metadata require repair before installation. We did not install it. Isolated offline `evaluate_success_rate` fixtures returned 1 and 0 as expected. `evaluate_frequency` returned **-0.5** for two messages with no mediator because it subtracts an assumed initial mediator turn. This metric is not reused. Full LLM simulation was not run.

## Owner security methodology

The [owner's Agent Security notes](https://app.notion.com/p/42a30da3260781839e23f4d2c30a99e2) choose [CaMeL](https://arxiv.org/abs/2503.18813)-inspired separation of trusted control and untrusted data, with [AgentDojo](https://arxiv.org/abs/2406.13352)-style adversarial evaluation. The [TOEG proposal](https://app.notion.com/p/42a30da32607818ca93fd12bed27be07) is a design hypothesis, not an established security result. We implement narrow typed boundaries, project ACLs, immutable snapshots, exact-source checks, human governance and no model execution tools. We do **not** claim formal CaMeL equivalence, prompt-injection immunity or benchmark reproduction.

## UI research and licensing boundary

Actual configured Refcat, Inspo and Made Good Designs searches ran on 9 December. Refcat returned locked WRITER/Zendesk screens without accessible images; no visual inspection is claimed. Inspo returned Smartsheet/Noun Project marketing examples, which are weak matches for this authenticated workflow. UI by [Made Good Designs — review pattern](https://madegooddesigns.com/inspiration/ui/payroll-pay-run-web-minimal-815ec07cc18d) supplied progressive review metadata; no screen code/art was copied. Existing approved Modern Guild components and tokens govern the implementation.

The [official builder challenge](https://qday.io/builder-challenge) confirms Aevum integration, demo/repository/documentation requirements and the December 11 deadline. These source inspections do not settle eligibility questions about external-code reuse. Our default is independent implementation with attribution; private repository visibility, project licensing and submission remain owner decisions.
