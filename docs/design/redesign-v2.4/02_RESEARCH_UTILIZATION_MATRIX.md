# Research utilization

Reviewed all 60 private registry entries and refreshed the 14 new evidence fields in place. Revisions link to upstream trees. [Manifest](research.json) records source hashes, dependency names, activity snapshot and installation hooks. Each of the fourteen was unarchived at inspection. The activity date is a push, not a support guarantee. Compare [V2.3](views/baseline/dashboard-768.png), [controlled pilots](pilots/engines.png), [recording](pilots/engines.webm) and [integrated dashboard](views/print/dashboard-768.png). The effects are observations on synthetic examples. Team identifiers denote the application area. The lead ran the shared tooling experiments.

| Source | Owner | License metadata and last push | Capability tested, effect, boundary and decision |
|---|---|---|---|
| [AntV Infographic](https://github.com/antvis/Infographic/tree/5e456896e2c9731c5f031a9a6b50c36eb856f585) · 5e456896e2 | C / lead | MIT · 2026-12-02 | AntV 0.2.20 · three checks diagram renders but type collapses. Retain separate rows. |
| [Tabler Icons](https://github.com/tabler/tabler-icons/tree/62682a5124e8b38c14378f07d3410b9b59ecda65) · 62682a5124 | B2 / lead | MIT · 2026-12-19 | Tabler 3.60.0 · local path subset, labeled review and dispute. B2 advances. |
| [Motion Primitives](https://github.com/ibelick/motion-primitives/tree/120f64f6ca60348e251f929e9c81f11ccbe45eda) · 120f64f6ca | E / lead | MIT · 2026-09-28 | Adapt transition-panel entry to CSS. Retain context on exit. No runtime package. |
| [Lottie Web](https://github.com/airbnb/lottie-web/tree/bede03d25d232826e0c9dca1733d542d8a7754fb) · bede03d25d | E / lead | MIT · 2025-09-01 | Lottie Web 5.13.0 · original three layers in pilot. No production player. |
| [visx](https://github.com/airbnb/visx/tree/485c0359664ee8e612992defb16e1f035ed40b23) · 485c035966 | D / lead | MIT · 2026-06-22 | visx 4 · 160/200/40 SVG widths. Native CSS avoids a second chart implementation. |
| [Iconify](https://github.com/iconify/iconify/tree/b523adf8118c5ff460b12903475da9c9007c2a48) · b523adf811 | B / lead | MIT · 2026-12-20 | Iconify utils · 15 catalog samples rendered, local Tabler paths extracted. |
| [Motion](https://github.com/motiondivision/motion/tree/95c12c662dafdc03a923567d930a132b33e585f4) · 95c12c662d | E / lead | MIT · 2026-12-20 | Motion 15 · one-shot feedback pilot. Use finite CSS for production. |
| [Lucide](https://github.com/lucide-icons/lucide/tree/800d7ece06c5849706e449a2de95437cdc769bf8) · 800d7ece06 | B1 / lead | NOASSERTION · 2026-12-20 | Lucide · five metaphors and B1 pilot. Magnifier misread as search. |
| [Lucide Animated](https://github.com/pqoqubbw/icons/tree/c7324af9a2c391b3f9e99694ba6e2b9650603e44) · c7324af9a2 | E / lead | MIT · 2026-12-14 | Adapt refresh rotation only during disabled feedback. No continuous loop. |
| [Text-to-Lottie](https://github.com/diffusionstudio/lottie/tree/3c72912fad543897f90045ed4d355813837927fc) · 3c72912fad | E / lead | MIT · 2026-07-25 | Official Skottie static build · original layers pinned at frames 0,14,40. Lab only. |
| [Phosphor React](https://github.com/phosphor-icons/react/tree/81ac06f9bf4b4dedf9b8fead0a1ebd47c41d67ef) · 81ac06f9bf | B / lead | MIT · 2026-01-06 | Phosphor · 20px comparison on five terms. Finer than Tabler. |
| [React Flow](https://github.com/xyflow/xyflow/tree/a50bf035631cc993177a5d93745363433bba71ab) · a50bf03563 | C / lead | MIT · 2026-12-17 | React Flow · two-node relationship tested. No canvas needed for one link. |
| [Motion Canvas](https://github.com/motion-canvas/motion-canvas/tree/7b91435c301d530351dcf5ebb91dd139c002e405) · 7b91435c30 | E / lead | MIT · 2026-07-02 | Motion Canvas · 30 easing samples in lab. Native transitions for product. |
| [Recharts](https://github.com/recharts/recharts/tree/58663fa91292ec4965821aad4eb8db21e294966d) · 58663fa912 | D / lead | MIT · 2026-12-20 | Recharts · 40/50/10 stack matches CSS for synthetic ledger. No runtime adoption. |

Lucide has compound licensing. See [notice](lab/B1/LICENSE-lucide.txt). Tabler attribution accompanies the production paths. The first-party Iconify utility and icon catalogs are build-time inputs in a scratch project. No icon API or external runtime service. Motion Primitives and animated Lucide are source adaptations of interaction patterns (enter without initial autoplay and a 50° refresh response), not upstream component executions. Motion Canvas is sampled in the [timing pilot](pilots/pilot.jsx), not a rendered film. No vendor score inferred from these tests.

## Isolation and replay

From repo root, create test-results/pilot24, copy [dependencies](pilots/dependencies.json) there as package.json and copy pilot.jsx and lottie.json alongside. In that directory run npm install --ignore-scripts --legacy-peer-deps --no-fund, then node node_modules/esbuild/bin/esbuild pilot.jsx --bundle --minify --outfile=out.js. From root run node scripts/pilot24.mjs. The initial 193-package audit reported zero issues. The 8.9 MB combined experiment embeds three full catalogs. It is excluded from the application. The React 19 test uses synthetic facts with no payment or service calls.

For Text-to-Lottie use the pinned player, npm install --ignore-scripts, copy the full CanvasKit WASM to public/canvaskit.wasm and [scene](pilots/lottie.json) to public/projects/northstar/scene-1. Local application control rejected native Rollup. Installing rollup@npm:@rollup/wasm-node@4 with scripts disabled supplied a portable build. Run node node_modules/vite/bin/vite.js build and node scripts/skia24.mjs from root with that build at test-results/player24/dist. The script serves the official static player from local files through intercepted requests. The editor's write and deletion endpoints stayed off. The isolated editor dependency audit reported four moderate issues. No player package shipped. See [0](pilots/frame-0.png), [14](pilots/frame-14.png), [40](pilots/frame-40.png). Skottie and Lottie Web verification were separate.

## Earlier research

The existing [V2.2 registry](../redesign-v2.2/02_RESEARCH_UTILIZATION_MATRIX.md) and [V2.3 additions](../redesign-v2.3/01_RESEARCH_UTILIZATION_MATRIX.md) retain revisions and limitations for the previous 46. Applied UI/UX Pro Max and Impeccable to compact text and contrast, Taste and MengTo to eliminate repeated scaffolding, Astryx and Superdesign to independent exploration, Jakub and Blode to type and symbol weight, Emil and Stageshow to click-driven demonstrations. gstack and Web Design Reviewer informed adverse-state inspection. WebGen-V and Vibe Design Arena informed section judgments with masked labels. These were applied methods, not new tools installed. Refcat returned budget-allocation screen metadata, Inspo returned two editorial finance references and Made Good Designs returned eight receipt symbol options. The visible label requirement survived the symbol tests. No third-party screen is copied.

### Historical inventory inspected

- Emil Kowalski — Skills
- Jakub Krehel — Interface Skills
- Matthew Blode — Agent Skills
- GitHub Awesome Copilot — Web Design Reviewer
- Superdesign — Agent skill
- Vibe Design Arena
- Benji Taylor — Stageshow
- Sony WebGen-V Bench
- MengTo — Skills
- gstack — Design review
- Sleek MCP
- Storybook
- Playwright MCP
- Awesome DESIGN.md
- Mantine
- shadcn/ui
- DesignBench
- Universal UI Skills
- Refcat / Inspo / Made Good Designs
- Playwright visual regression
- Awesome Design Agent Skills
- Vercel Agent Skills
- axe-core
- Design2Code
- Ant Design
- Chakra UI
- UI-Bench
- Design Skill (scanadi)
- Better Design
- Hallmark
- Penpot
- Agentic Design
- UXKIN Agent
- TypeUI
- Penpot AI Kit
- Google Stitch Skills
- Open Design
- UI/UX Pro Max
- Anthropic frontend-design
- OpenAI frontend design guidance
- Impeccable
- Astryx
- Get Design Done
- Taste Skill
- TasteCheck
- Onlook
