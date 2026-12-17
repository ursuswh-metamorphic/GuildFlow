# ProMediate · intervention is not consent

Liu et al., supplied [preprint v3](https://arxiv.org/abs/2510.25224v3), 5 May 2026, inventory M. [Microsoft source](https://github.com/microsoft/ProMediate-Eval/tree/6b4b857d1304a9f18ef100511d53f9694762f597). PDF page numbers below. This is the supplied preprint rather than a substituted proceedings version.

## Mechanism

Fig.1 p.2 and §§2–3 pp.3–6 combine multi-party simulated role play, a plug-in moderator and turn-wise evaluation. Six negotiation scenarios, competing, avoiding, accommodating and general conditions. The social layer distinguishes disagreement over framing, emotional disruption, reasoning constraints and conversational breakdown. These are judgments for evaluation, not private participant facts. InnerThought supplies participant speaking dynamics. A mediator intervention consumes a turn.

    initialize participant × topic attitudes and pairwise alignment
    each turn observe events, score whether to intervene
    if silent select simulated participant, else generate strategies
    assess each candidate, articulate highest scoring candidate
    update speaking participant’s mentioned topics, carry forward the rest
    judge pairwise alignment on five dimensions, then aggregate over pairs/topics

Algorithm 1 p.5 updates a speaker against other participants. Full initialization scales with topics times participant pairs. Incremental updates can still require O(topics × participants) judgments per turn. Sections 4.1–4.2 p.7 and Appendix E pp.22–28,33–35 specify three social candidates, drawing on facilitative, evaluative, transformative and problem-solving approaches. One timing, one generation, three ratings, one articulation imply six logical decisions on a speaking turn before simulation and judge overhead. This is a reconstruction, not measured billing.

## Caller and metric audit

multiparty_conversation_negotiate.py selects Social by name, default separate, GPT-4.1 and less frequent. experiment_example.sh instead uses o4-mini, competing and hmo. thoughtful_agents/models/social_mediator.py act dispatches separate versus combined. In decide_when an absent should_engage suppresses speech. Otherwise numeric rating >3.5 overrides the Boolean. Malformed parsing can leave prompt_response unset. generate_thoughts requests several alternatives at temperature 0.8, without a hard count of three. decide_how gathers ratings, selects max then articulates. Empty candidates can leave thoughts unassigned. Combined uses a different threshold comparison. Neither Generic nor Naive nor InnerThought is an interchangeable social baseline.

utils/saliency.py computes max of weighted interpretation and raw cosine, multiplied by item weight and decay raised to elapsed turns. Default decay 1 means no aging. MemoryStore.retrieve_top_k thresholds and slices, caller requests ten at 0.25 in evaluation and articulation. Reusing this across projects would be unsafe. No imported participant memories or internal reasoning.

Section 3.3 and Appendix C/D pp.18–21 distinguish last-ten minus first-ten agreement, per-topic progress per mention, reaction after a >0.1 drop within ten turns, subsequent progress, and GPT-4.1 ratings. scripts/evaluation.py evaluate_consensus_change returned 1 on a 0→1 step and None on nine observations. evaluate_frequency returns −0.5 on two lines without the presumed opening mediator. Do not silently clamp this baseline. The paper defines latency in turns yet Table 2 uses seconds. Keep these units separate.

## Evidence and transfer

Table 2 p.8 averages six scenarios × five runs per setting. With GPT-4.1 and competing mode, change is 6.83/7.01/10.65 percent for absent/generic/social. In avoiding mode it is 17.49/14.31/13.25. Higher intervention quality does not imply better agreement. Table 4 p.9 loads change and topic efficiency together, while intelligence loads below 0.4 on both factors. Claude Sonnet 4 simulates participants. Human verification §3.4 finds 83.5% yes for attitudes, 91% agreement on comparison direction. Section 4.2 p.7 reports 12 volunteers/60 conversations and 4.18/3.61. Appendix F.1 p.23 reports 60 volunteers, a pool of 200 and 4.35/3.87. The samples may differ. Do not pool them or use either as real client satisfaction.

GuildFlow separates when/how but does not generate or independently score three strategies. The [selection controls](../runs/controls-v1.json) freeze candidate options, varying ranking, text filtering and typed constraints. They expose a residual misleading summary. Human acceptability and effects of memory, saliency or extra inference remain untested. No preferences, votes or consent can be inferred from convergence.

### Executed follow-up

[Memory probe](../runs/memory-v1.json) runs the original scoring, recalibration and retrieval functions using synthetic long-term objects and NumPy 2.3.5. The enum is represented by two distinct strings and no upstream module is initialized. During backward replay, skipping a future item on update does not clear its pre-existing score. The top-k method consults saliency, not observation time. An external visibility filter is therefore required for historical queries over a mixed store. This is a counterexample to one transfer strategy, not an observed error rate in the published simulator.
