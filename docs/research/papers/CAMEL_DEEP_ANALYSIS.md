# CaMeL · controls, capabilities and policy

Debenedetti et al., *Defeating Prompt Injections by Design*, supplied [v2](https://arxiv.org/abs/2503.18813v2), 24 June 2025, inventory C, 125 pages. [Google Research code](https://github.com/google-research/camel-prompt-injection/tree/f083b6b396399d3b3c7f2ddaf613a5945eaf32d8). References below are PDF pages. Main mechanisms and selected appendix traces reviewed. No line-by-line attestation for the long transcript appendix.

## Security game versus mechanism

Sections 2–4 pp.2–6, Figures 3–4. Given a trusted user prompt, tools and attacker-controlled memory, success for the defender requires every executed tool, argument and state triple to be in the allowed set for that prompt. This set is conceptual. A concrete policy engine must approximate it. Limiting available actions, defining policy correctly and enforcing policy are separate obligations. A wrong but permitted summary or a person convinced by hostile text is outside this guarantee.

    trusted prompt and tool descriptions → privileged program
    tool results → tagged values, quarantined parser if needed
    derived value → dependencies, union of origins, intersection of allowed readers
    before effect → check policies over arguments and dependencies or deny
    on failure → withhold tainted error content from planner

Sections 5.1 onward, Figures 5–7 pp.7–11. Privileged model determines control flow. Quarantined model sees selected data and produces structured values without tools. In strict mode branch tests and loop iterables also induce dependencies. Normal value propagation misses some implicit control dependencies. Policy examples control recipient provenance and readability. One plan may invoke multiple Q calls and replanning on errors, so a two-model design does not imply two requests. An acyclic dependency walk needs at least the reachable nodes and edges, with additional set-operation costs.

## Actual implementation

main.py defaults MetadataEvalMode.NORMAL. src/camel/models.py make_tools_pipeline branches among native execution, replay using PrivilegedLLMReplayer with policies, and PrivilegedLLM with ADNoSecurityPolicyEngine. Treating a default run as fully policy-protected would be a measurement error. interpreter/interpreter.py _eval_if, _eval_for and _eval_call implement dispatch, with policy checks around lines 2050–2067. interpreter/value.py retains dependencies. capabilities/utils.py recursively intersects readers and unions origins. The trust predicate uses a predefined set including assistant and trusted tools. A cross-product deployment must explicitly justify that choice. The offline test executed those two recursive functions on a nested synthetic graph. Only reader a survived and all three declared origins survived. This is a narrow dataflow check. No generated program ran.

## Evidence and counterexamples

Section 6, pp.11–19 and Appendix B Tables 2,4 pp.33–34 compare native tool use and CaMeL on AgentDojo. For Claude 4 Sonnet, utility 86.6% versus 74.2%, attack counts 75 native, 13 without policy, 11 with policy. Counts depend on model, task and denominator. Section 6.2.1 p.14 describes 300 for Gemini 2.5 Pro before defense while Table 4 lists 163. Do not transplant the narrative pair as a verified aggregate. The authors discuss a display-based travel success and delegated banking instructions on p.15. These are different failure constructs. Section 6.5 p.19 reports median 2.82× input and 2.73× output tokens. Appendix F Table 13 p.40 gives 2.02× / 2.64× under attack. Different conditions and ratios should remain distinct.

Sections 7–10 pp.19–25 discuss implicit flows, exceptions, timing, stronger adversaries, declassification fatigue and future formal verification. Appendix H.3 pp.50–51 shows data influencing action selection. H.4 pp.52–124 groups failures into misunderstanding, data requiring action, assumptions, missing context, overreach, ambiguity, API documentation and environment defects. A final example p.125 illustrates an observable effect depending on a hidden fact. Blocking literal payloads does not provide noninterference.

## Transfer

GuildFlow fixes the calling program in Python. There is no need to let an LLM write tool programs to analyze a bounded issue. The deterministic policy boundary, immutable disclosure checks and disabled execution reduce reachable effects. They do not track general readers through arbitrary computations. Version 17 carries uncertainty across one lossy projection. A supported quote, a policy-allowed result and an authorized action must remain distinct. Do not advertise a CaMeL proof or enable model capabilities based on these controls.
