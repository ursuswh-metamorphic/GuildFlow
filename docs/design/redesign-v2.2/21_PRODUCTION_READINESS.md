# Release decision

Keep [PR 3](https://github.com/ursuswh-metamorphic/GuildFlow/pull/3) in draft against feature/ui-ux-redesign-v2.1. Review local browser results and the two verify jobs for the latest head. This is a synthetic testnet review. Do not publish, register, deploy, fund, approve transactions or merge as part of this evaluation.

## Rollback

Before merge leave the V2.1 branch at its reviewed revision. To reproduce it, create a separate checkout at 14a5d2d, install from the lockfile, build and serve locally. After a hypothetical authorized merge, revert the reviewed change through a new PR, preserving unrelated work. Restore UI and matching test scripts together. No schema migration, contract upgrade, chain replay or data rollback is involved. Recheck generated clients, unit tests, browser role checks and the local database bridge.

## Real-user decision

Recruit a client, contributor, lead and resolver. Give goals without control names. Ask for a teach-back of the signed obligation, changed deadline, proof limits, who can release a disputed amount and whether payment happened. Observe recovery from a stale draft and a wallet rejection with a permitted test setup. Stop on any authority misunderstanding. Include physical phones, a hardware keyboard and a screen reader. Record assistance, elapsed time, errors, exact selected share, consequences and recovery separately from synthetic counts. No real money.
