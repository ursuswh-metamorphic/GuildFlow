# Multilingual semantic extraction control

Hypothesis before fixture development: predicate-target decomposition retains compound actions that single-event extraction drops. Risk: conjunction scope, indirect objects and misleading reported speech can defeat literal cues.

The CPU baseline uses Unicode word boundaries, authority-aware command handling, explicit ID and ISO date pairing, dependency direction, and separate polarity for coordinated stance clauses. It supplies unresolved @yes, @no, @cancel and @first references to memory. It cannot authenticate actors. It drops quoted and negated turns wholesale. “I never approved A, but now I support B” therefore loses a valid event. Pairing dates by order can silently misattach a deadline when a sentence permutes arguments. Current IDs are single uppercase letters and conflict with first-person I. A development failure on four English turns prompted a subject cue change.

Development-only diagnostic from this directory:

~~~python
from bench import block
from extract import predict

for lang in ("en", "vi", "mixed"):
    full = one = indirect = 0
    for i in range(8):
        for actor, text, gold in block("dev", lang, i):
            p = predict(actor, text)
            indirect += sum(x[1].startswith("@") for x in p)

            def aligned(pred):
                return len(pred) == len(gold) and all(
                    x == y or (x[1].startswith("@") and x[0] == y[0] and x[2] == y[2])
                    for x, y in zip(pred, gold)
                )

            full += aligned(p)
            one += aligned(p[:1])
    print(lang, full, one, indirect)
~~~

All three printed 128, 112, 24. The second arm discards all but the first predicted action. This diagnostic masks every unresolved target so it cannot establish reference accuracy, semantic quality, or transfer. Repeated authored templates and dev tuning make this a narrow information-loss check. I ran no validation while building it. The parent trace already displayed the first English validation block before assignment, precluding a blinded claim. No paid resources or model calls.
