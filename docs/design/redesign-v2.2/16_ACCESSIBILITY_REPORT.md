# Browser and accessibility review

Chrome, reduced motion in the role suite. Seven viewport widths from 320 through 1440. Tests scan WCAG 2.0 and 2.1 A and AA tags using the axe Playwright adapter. The role harness rejects every reported violation on captured screens. The lead and onboarding suites also reject reported violations. See [role and bridge records](benchmarks/verification.txt), [lead cases](benchmarks/lead.json) and [pilot](research/pilot.json).

Keyboard checks cover Enter to open settings and forms, Escape back to the menu and evidence trigger, focus on the draft destination, links back to candidate text and a preserved message after declining to discard edits. The PostgreSQL exercise includes Enter on activity filters and opening a record. Scripted focus on a control does not establish a complete uninterrupted Tab path.

Inspect the [short preview](screenshots/after-stress/keyboard-320.png), [composer](screenshots/after-stress/composer-390.png), [incomplete signatures](screenshots/after/agreement-1440.png) and [allocation legend](screenshots/after-stress/client-ready-1440.png). Width checks cover document overflow and status clipping. Reduced height checks use bounding rectangles for the award and both consequences. The [round 8 defect](round8/legend-defect.png) shows why clean axe output was insufficient. Descendant spans inherited decorative pseudo-elements. Require exactly four markers attached to the four direct labels.

These samples cannot certify every combination of overlap, speech order, zoom or target accuracy. A real soft keyboard, touch exploration, screen reader reading of grouped numbers and full keyboard-only use remain release checks. No WCAG certification claimed.
