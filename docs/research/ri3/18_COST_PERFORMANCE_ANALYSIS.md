# 18 · Compute versus accuracy

[Registry](results/registry.json) sums 15 completed Qwen3-8B NF4 runs, 9 development, 4 validation and 2 test. 633 evaluated turn instances across repeated configurations, 753 logical generations (1.19 per turn), 377,918 input tokens, 16,566 output tokens and 1,391.181 seconds of run time. Tensor batches share GPU calls. Totals exclude interrupted work, CPU probes, startup and downloads. Token counts are model tokens, no external inference API bill.

| Split | Nondominated warm/run seconds and mean score | Interpretation |
|---|---|---|
| [Development](results/dev.md) | zero 51.89/.083, compact 60.06/.381, flatdemo 62.62/.428, gate 72.04/.483 | select adds 40.37 s to direct with no mean gain |
| [Validation](results/val.md) | compact 53.45/.196 | gate falls to .119 despite two stages |
| [Test](results/test.md) | compact 128.74/.424 | direct 253.96/.050, only these two locked |

Mean is the selection score. A different frontier results if optimizing input length or memory. Compact used 53,878 input and 1,034 output tokens against direct's 43,532 and 4,280 on test. At one call per turn, compact took 9.20 s per discussion amortized versus 18.14 s. Peak allocated memory 6.703 versus 6.578 GiB. This is a batched throughput comparison with different prompt and output lengths. One timing sample per condition, no service latency guarantee. Repeated full prefixes grow quadratically in total input with turn count at fixed message length, before the context cap. More stages or large active sets add further cost.

## Colab operational observations

One Tesla T4 at a time. Balance observations 117.99 CU before the first session, 117.25 before the resumed session and 116.84 immediately after stopping gf-ri3b. Observed drop 1.15 CU. The second session started about 12:57:13 UTC on 18 December 2026 and the stop request followed successful downloads at 13:20:07 UTC. CLI reported termination, 0 active assignments and 0.00 CU/h twice. Account debits can lag and include idle time. At the observed 1.32 CU/h, compact test generation alone corresponds to approximately .00337 CU per discussion versus .00665 for direct. These are computed estimates, not invoices. No units purchased. No conversion to currency assumed.

A later CLI reading around 13:22 UTC showed **116.73 CU**, a cumulative observed decrease of **1.26 CU** from opening. This supersedes the immediate balance for accounting. The rate remained zero with zero assignments. The fallback timer found the session already gone. No additional GPU was requested.
