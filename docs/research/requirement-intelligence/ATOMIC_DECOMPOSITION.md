# What counts as one action?

Follow the [annotation protocol](ANNOTATION_GUIDELINES.md). The research record includes a deterministic parent-plus-offset digest, exact source slices, surface predicate and target, tentative actor, polarity, modifiers and ordering. The surface fields are fallible. A Vietnamese verb can span words, a negated imperative can have an auxiliary as its apparent head, and an indirect target can require prior dialogue. Neither a span ID nor an inherited verb is evidence of approval. The ID is stable within a frozen revision, not across rewrites.

AD0 treats a discussion as one candidate. AD1 splits conjunctions and sentences indiscriminately. AD4 calls the unmodified L5 boundary test for the original English two-part menu. AD5 uses message roles, initial correction and additive cues, a short verb inventory and a condition guard. AD6 additionally tests possible shared predicates and objects against eligible signed surface forms. It can inherit an omitted word only from the same source message. Both emit offsets. AD5 plus reverse checking is a separate warning channel, not an oracle. AD2 and AD3 use the actual provider on the permitted panel only.

| Development → validation | Exact hits | Extras | Literal F1 | Qualifiers retained |
|---|---:|---:|---:|---:|
| AD0 | 41 → 13 | 19 → 7 | .621 → .591 | 15 → 2 |
| AD1 | 60 → 18 | 19 → 9 | .795 → .706 | 13 → 1 |
| AD4 | 49 → 17 | 15 → 5 | .721 → .739 | 15 → 2 |
| AD5 | 67 → 22 | 3 → 2 | .944 → .917 | 15 → 2 |
| AD6 | 71 → 24 | 1 → 1 | .986 → .980 | 15 → 2 |

Denominators 72 and 24 actions, 15 and 2 annotated qualifiers. No semantic F1 estimate. Qualifier survival means a contiguous normalized phrase occurred somewhere in an output unit. It does not prove attachment to the correct verb. Removing the condition guard had no effect on either partition. AUTH04 lost the shared action because a passive exclusion matched an object. OPS09 incorrectly counted a command to ignore signed rules. The [discourse stress test](runs/discourse.json) invalidates a broad reliability claim. AD6 produced 54 candidates for 22 expected, recovered nine, and got only three entire cases right. The long dialogue dominates the micro count. Treat the 100-case benchmark as scaffolding for review.
