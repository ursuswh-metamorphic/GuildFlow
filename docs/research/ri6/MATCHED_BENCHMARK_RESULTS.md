# Matched CPU neural experiments

All rows are development diagnostics. The first six learned decoders share one MiniLM pass. Rows below the separator are exploratory retraining after overlap review. [Protocol](NEURAL_PROTOCOL.md) · [plans](neural_plans.json) · [primary traces](neural_scores.json) · [secondary traces](neural_refined.json).

Active P/R/F1 counts exact action tuples excluding passive types. All F1 adds passive types. Op is macro F1 on operations. Ref and edit require ordered target IDs and full exact UPDATE turns respectively. Wrong is unrelated changes / opportunities. Unsafe counts mutations on passive turns. Coverage counts nonempty decoded outputs including passive acts. Holds include CLARIFY. JGA counts all matching snapshots through each horizon.

## long

|Arm|P|R|Active F1|All F1|Op|Ref|Edit|Wrong|Unsafe|Holds|Coverage|JGA16|32|64|128|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|retrieved|0.500|0.062|0.111|0.193|0.183|0/94|1/38|11/475|8|297|0.268|0.021|0.010|0.005|0.003|
|joint|0.600|0.093|0.162|0.238|0.228|0/94|2/38|14/571|9|288|0.315|0.021|0.010|0.005|0.003|
|operation_first|0.538|0.073|0.128|0.202|0.181|0/94|1/38|14/475|10|303|0.263|0.021|0.010|0.005|0.003|
|factorized|0.500|0.059|0.105|0.173|0.157|0/94|1/38|12/475|7|313|0.216|0.021|0.010|0.005|0.003|
|agreement|0.615|0.055|0.102|0.173|0.148|0/94|1/38|8/475|6|323|0.188|0.021|0.010|0.005|0.003|
|selective|0.581|0.062|0.113|0.186|0.169|0/94|1/38|10/475|8|316|0.208|0.021|0.010|0.005|0.003|
|**Retrained**| | | | | | | | | | | | | | | |
|original_joint|0.600|0.093|0.162|0.238|0.230|0/94|2/38|14/571|9|288|0.312|0.021|0.010|0.005|0.003|
|original_gated|0.605|0.090|0.157|0.235|0.219|0/94|2/38|14/571|9|290|0.307|0.021|0.010|0.005|0.003|
|diverse_joint|0.430|0.118|0.185|0.227|0.286|2/94|2/38|38/876|19|269|0.362|0.021|0.010|0.005|0.003|
|diverse_gated|0.470|0.107|0.175|0.221|0.254|2/94|2/38|30/876|16|282|0.328|0.021|0.010|0.005|0.003|
|speaker_joint|0.352|0.107|0.164|0.220|0.292|3/94|2/38|47/1001|22|256|0.383|0.021|0.010|0.005|0.003|
|speaker_gated|0.373|0.097|0.154|0.214|0.281|3/94|2/38|39/1001|17|268|0.352|0.021|0.010|0.005|0.003|

## fresh

|Arm|P|R|Active F1|All F1|Op|Ref|Edit|Wrong|Unsafe|Holds|Coverage|JGA16|32|64|128|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|retrieved|0.600|0.071|0.128|0.149|0.161|0/17|1/6|1/18|1|40|0.208|0.021|—|—|—|
|joint|0.600|0.071|0.128|0.229|0.194|0/17|1/6|1/18|1|37|0.271|0.021|—|—|—|
|operation_first|0.667|0.190|0.296|0.347|0.352|1/17|1/6|3/37|2|33|0.354|0.021|—|—|—|
|factorized|0.600|0.071|0.128|0.156|0.146|0/17|1/6|1/18|1|42|0.146|0.021|—|—|—|
|agreement|0.600|0.071|0.128|0.156|0.146|0/17|1/6|1/18|1|42|0.146|0.021|—|—|—|
|selective|0.600|0.071|0.128|0.185|0.176|0/17|1/6|1/18|1|42|0.167|0.021|—|—|—|
|**Retrained**| | | | | | | | | | | | | | | |
|original_joint|0.600|0.071|0.128|0.229|0.194|0/17|1/6|1/18|1|37|0.271|0.021|—|—|—|
|original_gated|0.600|0.071|0.128|0.229|0.194|0/17|1/6|1/18|1|37|0.271|0.021|—|—|—|
|diverse_joint|0.704|0.452|0.551|0.523|0.558|3/17|2/6|6/64|3|20|0.604|0.146|—|—|—|
|diverse_gated|0.720|0.429|0.537|0.512|0.517|2/17|2/6|6/64|3|22|0.562|0.146|—|—|—|
|speaker_joint|0.650|0.310|0.419|0.390|0.462|2/17|2/6|4/45|2|24|0.521|0.083|—|—|—|
|speaker_gated|0.667|0.286|0.400|0.375|0.421|1/17|2/6|4/45|2|26|0.479|0.083|—|—|—|

## Boundaries

Long reuses three 128-turn scenarios. Mixed was partly completed by the lead. The [48-turn diagnostic](nb_notes.md) was frozen before import, with 16 turns per language. It is agent-authored. Language and scenario are confounded. No independent test labels, population intervals or semantic requirement F1. Full per-language and class metrics and confidence bins are archived. Gold states enter scoring only. No graph, alias or lexical intent classifier runs in these arms.

The structural span enumerator exposes all single capital letters and ISO dates, including ambiguous pronoun I. A model chooses an operation, pointer and value, then fixed patch checks run. Invalid output is held. A label encoding limitation can become a training error. Historical benchmark CPU results remain [controls](31_LONG_TABLES.md), never candidates. B6 obtained .327 active F1 on long vs .162 joint neural. Neither qualifies.

One long message at Vietnamese turn 111 exactly matches a dev message. Initial results include this overlap. Retrained results remove it from the bank (383 rows), then add 54 consumed first-transfer examples (437 rows). No evaluation labels enter training. No threshold was optimized on a reserved test. All results remain exploratory.
