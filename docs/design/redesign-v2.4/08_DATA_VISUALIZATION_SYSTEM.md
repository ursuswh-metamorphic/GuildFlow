# Financial and record grammar

[Engine test](pilots/engines.png) used the same 3,000,000 base units in native CSS, Recharts and visx. The segments at 400px were 160, 200 and 40 for paid, pending and disputed. Refund zero contributes zero width. The three outputs conveyed equivalent information. The production [Allocation](../../../apps/web/components/dispatch.tsx) uses integer checks and native CSS. Outstanding includes disputed value. Pending subtracts disputed amounts. Never add the latter to outstanding. Reconcile paid + outstanding + refunds with the funded total. Inconsistent sums suppress the chart. A proportional bar is an approximate guide using floored parts per million. The exact text is authoritative. See [zero, mixed and invalid snapshots](ledger-test.txt).

[First data trial](arena/r1/D-sheet.png) favored the legible bracket. [Second](arena/r2/D-sheet.png) favored an explicit sum over blocks suggesting fixed increments. In the [third](arena/r3/R-sheet.png), plus signs could suggest credits, three narrow columns could collide and W switched denominators. Preserve one funded denominator across screens and an explicit subtotal with its disputed component.

| Question | Presentation and limit |
|---|---|
| Budget and funding | Confirmed snapshot and labeled breakdown. No projected receipts mixed into the bar. |
| Contributor split and settlement | Address rows, version, exact units, deadlines, status. Preview labels both sides before a decision. |
| Milestone progress and accepted work | Per-task state and funded tranche facts. A completed task alone releases nothing. |
| Evidence and dependencies | Separate source, proof and acceptance. The two-node React Flow test spent 108px to make one link. Keep direct links and advisory relationships in context. |
| Revisions, scope and participants | Version rail, labeled signed versus proposed text, per-party signature history and advisory vote count. No voting threshold inferred. |

AntV's horizontal infographic fitted three checks but the labels shrank and arrows suggested an approval pipeline. The record uses independent, equally readable rows.
