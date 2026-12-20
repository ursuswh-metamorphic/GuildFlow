# Ablations and interactions

* E5.1 cumulative extraction changes .2564 → .6667 → .7556 → .8293 literal tuple F1. The first gain includes connective labels. Order effects remain confounded.
* M2 adding multiple cues increased validation macro F1 from .2643 to .3039 but reduced exact sets from 141 to 128. Boundary changes in round two did not change the aggregate dev F1. They were informed by validation failure.
* D1 crosses delivery and prior corruption. Clean patch versus snapshot 4 versus 2 successful repairs out of 4. Dirty patch versus snapshot 0 versus 6 of 12. A snapshot can accidentally restore missing truth because the fixture supplies a correct replacement. Removing source checks admitted 64 of 112 faulty patch requests.
* Retrieval crosses width and memory. Removing edges loses aliases. Width also adds collisions. Join and graph agree under the same complete histories. A recent-only score can improve through increased abstention while finding zero positive targets.
* Security grammar and cue arms tie on F1 with different error costs. The payload mutation test was added after observing the tie. Keep it exploratory.

No C0–C5 model interaction estimate. Do not add component effects from different sample spaces.

[Follow-up protocol](followup.md) and [results](HELIUM_4096.md). The new experiment varies the ceiling, batch size and thinking setting separately. The full prompt and labels were preserved. The smaller calls necessarily changed the response count, position and surrounding items. There was one generation per input configuration, no randomized order or replication. Do not use this for an estimate of deployment latency or semantic F1.
