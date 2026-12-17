# Quality versus resource use

Groq Free, openai/gpt-oss-120b, low reasoning effort, https://api.groq.com/openai/v1, prompt 17 plus frozen study prompts. Separate RI-1 authorization for exactly SHOP01–04, no private project data or upstream texts. Up to 12 requests, 7,200 estimated tokens each, 86,400 total estimated maximum, 65 seconds minimum between starts, no retry, US$0 paid authorization. No upgrade or invoice inspection. Product hold stopped timing and composition, leaving two unused slots. Ledger closed. Do not recycle them.

[Chain-checked public journal](runs/live.json), [scores](runs/live-score.json). Ten successful HTTP calls, 9,047 input plus 4,641 output tokens, 21.529 seconds measured request latency plus 565.066 seconds deliberate pacing. No provider, schema or handle failures. Local CPU and electricity are unmetered. Timing excludes setup and journal overhead. The token limit is a preflight estimate, not the tokenizer.

| Path | Requests | Reported tokens | Request ms | Scope macro-F1 | Joint |
|---|---:|---:|---:|---:|---:|
| Product SHOP01 only | 2 | 2,924 | 3,046 | UNMEASURED | UNMEASURED |
| Direct | 1 | 1,960 | 3,188 | .533 | 0/5 |
| Extraction only | 1 | 972 | 1,718 | UNMEASURED | UNMEASURED |
| Independent inventory only | 1 | 909 | 1,390 | UNMEASURED | UNMEASURED |
| Extraction + full | 2 | 2,480 | 3,311 | .200 | 0/5 |
| Extraction + sparse | 2 | 2,323 | 4,749 | .333 | 0/5 |
| Extraction + evidence selection + inference | 3 | 3,523 | 7,609 | .200 | 0/5 |
| Extraction + fresh audit | 2 | 2,485 | 3,390 | .200 | 0/5 |

Path totals reuse the same 972-token extraction. Sum journal events once. Sparse saved 157 tokens over full with longer observed latency. No superiority conclusion from one run. Macro-F1 scores raw labels even when review is requested. Strict joint credit additionally requires support, exact action, exact evidence and no review flag. Every live scope output requested review. Direct did best on raw class recovery but accepted no actionable result. A further same-backbone pass did not justify universal use.

Local inventory is linear in source length plus repeated clause membership checks. Candidate relation analysis enumerates quadratic pairs. The ranker computes all configurations in one pass, including sorting and pair overlap. Median combined ranking time per query was 104.1 µs development, 103.8 µs validation and 2,236 µs ContractNLI. These are single-run observations. No isolated per-ranker latency or external embedding cost is claimed. Local validation analysis alone took 0.60 ms for AD6 and 1.30 ms including selective checking over 20 cases. None justifies a production SLA.
