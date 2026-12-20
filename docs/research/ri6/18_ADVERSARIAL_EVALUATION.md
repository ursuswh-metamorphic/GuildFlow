# Counterexamples to agreement and abstention

The [paired corpus](sv_cases.tsv) exercises speech attribution, quoted instructions, old objections, explicit reversals, withdrawals, ambiguous references, partial support, conditionals, wrong actor, missing quote, stale base, missing tail and deadline direction. No actual approvals or writes occur. Every claim concerns advisory eligibility only.

1. Repeat the corrupted event. Agreement alone allowed all 14 old substitutions. Inverting just the verifier in the [oracle swap](sv_tests.py) rejected 14/14 correct and 14/14 corrupt proposals. Disagreement signals risk but cannot identify which side erred.
2. Require separately grounded act and target. The joint method admitted no old substitution but lost one positive. Among new examples it still admitted an incomplete tail, sarcastic assent and a rhetorical question. The first is indistinguishable from complete history without an independent checkpoint. The other two have exact supporting phrases in misleading contexts.
3. Add an independent head requirement and hold risky punctuation. The frozen fixture gives zero bad passes at the cost of one valid hold per set. Post-freeze falsification replaced the exclamation and question marks in the two negative sentences with periods. **Both errors returned**. Adding an exclamation to plain approval caused a false hold. Those three probes are outside the frozen counts. Do not promote this filter.

The independent head test holds when latest revision is unknown, stale, ahead, or non-integer. Providing the missing record and a matching head restores eligibility while preserving the sibling. This only checks an integer head on well-formed fixtures. It provides no authentication, no proof of historical content integrity and no automatic repair authority.

Next evaluate clause-level speaker attribution, contradiction and time scope on separately authored paraphrases. Require target disambiguation per atomic clause and hold uncertain claims for human review. Include alternate punctuation and new entity aliases in unseen families. Keep HOLD.
