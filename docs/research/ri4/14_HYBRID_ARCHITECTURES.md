# What actually runs

All arms use [the pinned generator](../ri3/implementations/model.py), current utterance, predicted live entries, [arm-specific context](engine.py), a single inert completion and the locked tracker. B1 uses the original four examples and exact prompt. B0 is an improved-design control with two more demonstrations and explicit edit guidance. Its strength has to be measured. The graph intervention is the projection of origin and latest accepted revision links. It does not include inferred contractual dependencies. H4/H5 add two veto rules, not a learned entailment service.

| Arm | History | Edit | Additional treatment |
|---|---|---|---|
| B1 | all | row | RI3 Compact unchanged |
| B0 | all | row | six demonstrations |
| B2 | all | sparse | B0 with changed-field object |
| B3 | top two | sparse | lexical overlap, recency ties |
| H1 | top two | row | source and latest revision bonuses |
| H2 | top two | sparse | same projection as H1 |
| H3 | H2 | sparse | enumerate actions and preserve scope |
| H4 | H2 | sparse | guard polarity cues and condition deletion |
| H5 | H2 | sparse | both H3 and H4 treatments |
| C0 | all | row | B0 with named operation |
| C2 | all | sparse | B2 with named operation |
| R1 | all | row plus pointer | B1 with deterministic owner and literal edit proposal taking precedence if structurally valid |

All modes retain the entire active map. B3 and H2 rank earlier messages, they do not remove active candidates. Rank uses lowercase word-set intersections. Graph mode adds term overlap and a same-speaker bonus to the creation and most recent revision turns for each active item. This can be a flat join. A higher score cannot establish the need for graph storage. Stance and assignment authority are separate from message retrieval. Scope binding and transactional CAS remain isolated control experiments. The model arms do not provide them.

The two demonstration families differ in count, language instructions and coverage. B0 versus B1 is a package test. C0/C2 isolate the operation encoding within each six-demo arm, allowing different tokenization. R1 uses no extra model tokens for the router, but later prompts can drift after a different event. It was designed from developer examples and may overfit numeric and temporal phrases.
