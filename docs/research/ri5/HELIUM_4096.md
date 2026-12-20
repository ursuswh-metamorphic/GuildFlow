# Helium 4096 · four live generations

[Protocol](followup.md) · [raw predictions and metadata](helium4096.json) · [replay](score_followup.py) · [previous pilot](HELIUM_RESULTS.md). Exact SDK model version returned was gemini-helium, google-genai 3.12.0. The original owner-confirmed Free Tier credential was used throughout. No second key, top-up, paid provider selection, billing change, external tools, quota rotation or GPU. Billing statements and remaining project quota cannot be verified from generation responses.

| Output limit | Grouping | Thinking | Exact | Input | Visible | Reasoning | Total | Request seconds |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 1024 historical | 10 | Default | 0/10 invalid | 480 | 49 | 975 | 1504 | 4.484 |
| 4096 | 10 | Default | 9/10 | 480 | 57 | 1102 | 1639 | 5.609 |
| 4096 | 10 | MINIMAL | 10/10 | 480 | 96 | unreported | 576 | 11.063 |
| 4096 | 5 + 5 | Default | 10/10 | 761 | 74 | 1205 | 2040 | 10.469 |

The new run used 4255 tokens over four STOP responses. Total call duration 27.141 seconds, excluding discovery and the deliberate 65-second waits. The two half batches scored 5/5 each, consuming 773 and 1267 tokens respectively. The original pilot is excluded from these totals. MINIMAL returned null for thinking tokens. Visible plus input tokens account for the entire reported total. No unsupported assumption of disabled reasoning.

## Interpretation

All new requests returned valid JSON. The full default call used 1159 generated tokens including reasoning, exceeding the old 1024 allowance. The old invalid document cannot establish ten semantic errors. The full default response missed only question 8 under the frozen exact key, returning “by dusk” instead of “dusk” and correctly preserving “if dry”. The other two configurations matched both fields. No post-hoc credit.

MINIMAL used 64.9% fewer total tokens than full default and 71.8% fewer than split default. It was the slowest in this single run. Splitting duplicated instructions and schema and needed two calls. Keep 4096 MINIMAL as the next research control for token efficiency, with split batches as a comparator. Do not claim latency superiority, statistical significance or improved semantic reasoning. The questions are the same ten authored examples, not thirty independent observations. No production or shadow use. Next test fresh multilingual corrections, contrast ambiguous deadlines and evaluate multi-turn preservation with blind labels.

[Google thinking levels](https://ai.google.dev/gemini-api/docs/thinking) distinguish the model default from explicit MINIMAL. [Rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) belong to a project. A separate Tier 1 quota table cannot establish a larger free allowance.

Offline checks in [26](26_REPRODUCIBILITY_GUIDE.md) passed including six new controls. An independent full model comparison remains outside this follow-up.
