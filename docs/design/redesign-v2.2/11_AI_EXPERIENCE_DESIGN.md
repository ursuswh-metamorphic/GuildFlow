# Reading a suggestion and replying safely

Start in Discuss. Inspect the [saved conversation](screenshots/after/memory-390.png). Select an issue to see the [source and signed context](screenshots/after-stress/questions-390.png). The quote is historical even during revalidation. A stored quote establishes what was recorded. A current analysis still requires human review.

Use Draft question to place editable text in the discussion composer. Existing text is preserved. Focus moves to [the destination](screenshots/after-stress/composer-390.png). Inspect the cited candidate to correct inaccurate wording. A clarification posts to discussion. It cannot change a signed scope. A separate proposal requires review, signatures and activation. Existing funding retains its original version.

## Failures and recovery

A delayed check previously removed the quote on selection. Keeping it visible as history avoids forcing users to open an older disclosure and preserves the freshness restriction. When analysis changes, a second suggestion must never silently relabel a draft. Require an explicit decision to clear or keep the text manually. Confirm before discarding work on issue change. Check for updates re-reads the conversation. Offline analysis leaves manual discussion available.

The stress test in scripts/ux-roles.mjs switches analyses after editing, checks the blocked state and recovers. Its fixtures exercise the UI contract. They provide no evidence of live model accuracy, hallucination rate or provider reliability.
