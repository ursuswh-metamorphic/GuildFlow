# Modern Guild · approved design system

![Assembly moodboard](docs/design/v2/qa/screens/assembly-mood-1440.jpg)

Owner selected Concept C (assembly) on 29 November 2026. G-DESIGN is closed after verification against the v2 prototype. This file governs the production frontend. The original draft and gallery remain historical review artifacts.

**Personality.** A shared dispatch room for an independent team. The dark field, condensed titles and square index create a technical identity. A single pale survey print helps a contributor recognize the active project at a glance.

| Design token | Value or rule |
|---|---|
| Page / panel | `#172330` / `#1E2E3D` |
| Ink / secondary text | `#F2F3EB` / `#B2C2D1` |
| Interactive signal | `#DFED88` with `#202E24` text |
| Rule / muted panel | `#445666` / `#2D4053` |
| Display / reading | Barlow Condensed semibold / DM Sans. Use uppercase for short headings and sentence case for evidence. Keep full numeric precision in sans-serif. |
| Rhythm | Compact 168px rail, 20px dispatch gutter and 2px corners. Favor dividers and shared surfaces over nested cards. |

**Structure.** Pair the active commission with a live decision queue. Put evidence and accounts directly below. On desktop a narrow decision or context column precedes the wider record visually. On mobile the evidence is read before its final action. The resolver navigation reduces to the assigned case and an explicit exit from the role preview.

**Components and art.** A square hatch mark, restrained line glyphs and citron action borders distinguish navigation from evidence. The original isometric terrain consists of stacked blue survey blocks with a highlighted summit. It represents project identity; heights encode no business metric. Confirmations use the same exact amounts and fixed names as the other directions.

**Small screens and motion.** Keep the compact text/terrain cover, stack the queue and separate the client share from surrounding text with a small receipt strip. Give menus, tabs and decision buttons a 44px mobile target. Use a 140ms color transition and a short dialog entrance. Preserve an immediate reduced-motion path.

[Workspace](docs/design/v2/qa/screens/assembly-workspace-1440.jpg) · [Payment confirmation](docs/design/v2/qa/screens/assembly-payment-confirmation-1440.jpg) · [Editable tokens and rules](docs/design/v2/prototypes/studio.css)

## Production interaction rules

Use actual authenticated API records. Preserve unknown, loading, empty and failed reads. Restrict product navigation to the user's project role. Cookie sessions use HttpOnly storage and synchronizer CSRF. Keep full integer token precision. Show the chain, fixed recipients, signed timers and irreversible consequence before requesting the user's wallet.

Review the complete manifest and recompute its commitments before EIP-712 signing. Task coordination, evidence provenance, inclusion, financial acceptance and confirmed settlement are distinct facts. Receipt submission stays pending until canonical backend verification. Read failures disable financial decisions. The owner approves public-chain broadcasts separately.

Phase 4 owner authorization (9 December 2026) adds advisory agreement intelligence and mediation inside this visual system. Label generated content and uncertainty, show exact sources, preserve productive silence, and require explicit human proposal review. Intelligence has no signing, voting or settlement authority. Advanced autonomous execution remains deferred.
