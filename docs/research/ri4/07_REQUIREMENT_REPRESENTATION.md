# 07 · Atomic requirements and modifier scope

## Candidate representation

Use one speaker-attributed parent event. Link each candidate action to that event and to a distinct stable requirement ID after review. Each edit supplies its expected revision. Preserve the raw source, its turn index and original speaker. Keep actor unknown unless named, with modality and polarity separately available. Shared objects may link to a common literal span. Distinguish the connective between actions from a connective inside a condition. An AND group can require several distinct deliverables. OR preserves a choice, and a bundle stays indivisible. Keep the original exception wording, quantity with unit and time phrase, avoiding inferred dates or normalized financial values. Reference ambiguous scopes for review. No generated record authorizes a change.

The CPU probe tests only action, literal object including units, qualifier including deadline, polarity and logical type. Parent identity, modality, actor and versioning are outside this isolated task. Do not infer a gain from adding untested fields.

## Prior findings and adaptations

[OpenIE6](https://aclanthology.org/2020.emnlp-main.306.pdf) detects coordination boundaries and splits before extraction. Its [GPL source](https://github.com/dair-iitd/openie6) and CaRB results concern open relations. [RI-2](../ri2/REPRODUCTION.md) ran the split component with supplied boundaries and found the same fragments for AND and OR. Here we implement our own controlled boundary rules retaining connective type. No neural checkpoint, grid training or upstream code reuse. [Claimify](https://aclanthology.org/2025.acl-long.348/) motivates checking minimal propositions for contextual fidelity. Our mutation check tests only surface support. Claim detection scores cannot substitute for requirement evaluation.

[RI-1 AD6](../requirement-intelligence/ATOMIC_DECOMPOSITION.md) recovered nine of 22 items on discourse stress. [RI-3 Propositionizer](../ri3/analysis/atom.md) merged two duties and invented a reply. RI-3 compact enforces a maximum of two items and its atomicity indicator checks ADD cardinality. Correct cardinality does not imply correct attachments. Evaluate qualifier preservation and whole-turn correctness separately before accepting edits.

## CPU experiment

[Executable and labels](atoms/probe.py) · [Raw predictions, mutations and counts](atoms/results.json). Run python -B atoms/probe.py from docs/research/ri4 with standard Python. Ruff check passed following automatic import sorting and literal dictionary cleanup. No remote inference. The analyst designed both grammar and labels, with eight matched constructions in three languages or language mixtures. These 24 fixtures are implementation checks. After observing perfect local fit, six extra author-created stress probes were added without revising the grammar. Neither group is independent ground truth. No locked benchmark examples were used.

| Intervention | Action + object hits /39 | All five fields /39 | Correct turns /24 | Exact F1 | Stress F1 |
|---|---:|---:|---:|---:|---:|
| Whole phrase | 6 | 3 | 3 | .0952 | .0000 |
| Split every coordinator | 24 | 18 | 9 | .4138 | .2353 |
| Typed grouping plus shared object | 36 | 27 | 15 | .6923 | .2353 |
| Also propagate missing qualifier from right | 36 | 30 | 18 | .7692 | .3529 |
| Limit propagation to shared objects and handle prefixes | 39 | 39 | 24 | 1 | .3529 |

Exact F1 uses twice the multiset intersection divided by total predicted and annotated atoms, matching within turns. A turn requires both multisets to agree. The last contrast changes two behaviors together. Propagating a deadline across two fully expressed clauses erroneously qualifies the left clause under this convention. Other readings are possible. Multiword predicates, exceptions outside the lexicon, and coordination within a subordinate clause broke the local reader on five of six stress turns. It recovered only three of eight exact atoms with nine predicted.

Changing quantity, dropping nonempty qualifiers, flipping polarity or switching logic on the first labeled item generated 93 mutations. A substring check on action, object and qualifier missed all 69 non-quantity corruptions. This tests a weak filter and does not reproduce the full GuildFlow validator. Keep source-linked logic and scope explicit for comparison. Reject deploying this handcrafted parser or admitting updates based on literal overlap. Test a proposed decomposition jointly against its original turn and alternative scopes before assignment to stable IDs.
