# Tool selection and controlled trial · 18 December 2026

**Recommendation.** Keep Playwright Test and axe in the existing test pipeline. Compare the single Astryx status badge against a wrapping native label before expanding any framework. Use a shared, versioned brief and independent browser trials to evaluate design changes. No external design editor, model invocation or project upload is needed for these checks.

## Evidence and installation

[Machine-readable register](tools.json) records the 28 GitHub repository names, exact default-branch commits, README links and first result from the GitHub releases endpoint on the inspection date. The first listed release may be a prerelease, an extension or a single package in a monorepo. A dash means the query yielded no tag. Commit and tag need not coincide. Each source link below targets its pinned README. GitHub license identifiers are supplemented by README terms where noted. In particular, treat [Design2Code](https://github.com/NoviScl/Design2Code) as research only pending clarification. The [frontend-design license](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/frontend-design/LICENSE.txt) covers the cited skill.

**Source only** means documentation reviewed without local installation or execution in this trial. Reference means adapt a question or method, defer means reconsider for another milestone, reject means exclude from this scope. No timings, bundle cost or quality advantage were inferred for uninstalled candidates. Recommendations concern the stated use case.

The integration worktree used `npm ci --ignore-scripts --prefer-offline --no-audit --no-fund` with the existing lock, followed by `npm run build`. See [npm ci](https://docs.npmjs.com/cli/v10/commands/npm-ci), [Astryx](https://astryx.atmeta.com/) and the [Playwright accessibility guide](https://playwright.dev/docs/accessibility-testing). Installed package manifests verified Next 16.4.6, React 19.3.1, StyleX 0.19.2, Astryx core and neutral 0.7.28. [Playwright Test](https://github.com/microsoft/playwright) 1.65.1 (Apache-2.0) launched Chrome. Both axe-core and @axe-core/playwright are 4.14.1 (MPL-2.0). The adapter ran on concept pages, including a 390px advisory prototype pass with zero reported violations under WCAG 2 A/AA and 2.1 A/AA. Refer to [benchmark results](benchmarks/results.md) for other runs. The Playwright MCP package was not installed.

## Art direction and critique

| Source · commit | Release | License | Execution | Decision and finding |
|---|---|---|---|---|
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable/blob/e27f603ee6259fd7a7bc1429b9006a1bb3f16bca/README.md) · e27f603ee6 | [ext-v1.5.6](https://github.com/pbakaus/impeccable/releases/tag/ext-v1.5.6) | Apache-2.0 | Source only | **Defer**. Splits critique from audit. Useful for questioning type density before a contrast pass. Project initialization overlaps the existing design contract. |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/33026f90ac8b5f9953d8e4c8c33c7c695b072d1e/README.md) · 33026f90ac | [v2.15.0](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/releases/tag/v2.15.0) | MIT | Source only | **Defer**. Generates industry style, type and color guidance. A marketplace template cannot decide whether a contributor can approve work. Test on public pages only if revisited. |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/README.md) · 04977e15f3 | — | MIT | Source only | **Reject**. Theme sampling and browser lint target repetitive layouts. Catalog themes risk replacing project cues. Photography would need per-asset attribution checks. |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill/blob/bada7b70eb0c0f0d59ebfeac5c3022d54646b0eb/README.md) · bada7b70eb | [v2.6.0](https://github.com/Leonxlnx/taste-skill/releases/tag/v2.6.0) | MIT | Source only | **Defer**. Browser checks and phone copy guidance suit onboarding. Motion and brand treatments need reduced-motion and long-number tests before use on settlement. |
| [anthropics/skills](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/README.md) · c82f95bc9d | — | Apache-2.0 for frontend-design only | Source only | **Reference**. Frontend design ties composition and typography to the subject. Apply that question to review queues. Other skills have separate terms. |

## Design workflows

| Source · commit | Release | License | Execution | Decision and finding |
|---|---|---|---|---|
| [Hyper-AI-Lab/agentic-design](https://github.com/Hyper-AI-Lab/agentic-design/blob/b021fdf581b033c9ed1c0a43759a1ea0054094c7/README.md) · b021fdf581 | — | Apache-2.0 | Source only | **Defer**. Detector and DESIGN lint helpers distinguish measured defects from taste. Installer asks for Node ≥22.20, above local 22.14.0. No toolchain upgrade for a critique. |
| [Moddingflow/better-design](https://github.com/Moddingflow/better-design/blob/c373ad7fa122b8c0d63b1be756443cc93a56e71d/README.md) · c373ad7fa1 | [v1.8.0](https://github.com/Moddingflow/better-design/releases/tag/v1.8.0) | MIT | Source only | **Reference**. Links rendered, measured targets to shared DESIGN.md. Useful for mobile decision controls. Its own blind comparisons cannot rank this app. |
| [hegemonart/get-design-done](https://github.com/hegemonart/get-design-done/blob/241a2891eca8469918773517f1c27fde94efb2b4/README.md) · 241a2891ec | [v1.60.4](https://github.com/hegemonart/get-design-done/releases/tag/v1.60.4) | MIT | Source only | **Defer**. Brief through verification stages can retain decisions across agents. A second planning system duplicates the existing Git and Notion trail. |
| [KyaniteLabs/tastecheck](https://github.com/KyaniteLabs/tastecheck/blob/d8cd6bb062182b4ae60a03d8a19f7dc99cb83885/README.md) · d8cd6bb062 | [v2.0.1](https://github.com/KyaniteLabs/tastecheck/releases/tag/v2.0.1) | MIT | Source only | **Defer**. Interview, cleanup and gated review support objections. A second DESIGN-SYSTEM.md would split authority. Automated ship advice cannot authorize merge. |
| [bergside/typeui](https://github.com/bergside/typeui/blob/efc5f21dff38692e4eaffc304fed465d7cb531e8/README.md) · efc5f21dff | [v1.0.0](https://github.com/bergside/typeui/releases/tag/v1.0.0) | MIT per README for CLI and public registry, GitHub NOASSERTION | Source only | **Defer**. Prompts and registry offer layout variation. Additional MCP and service terms add little for controlled same-data comparisons. |

## Collaborative prototyping

| Source · commit | Release | License | Execution | Decision and finding |
|---|---|---|---|---|
| [nexu-io/open-design](https://github.com/nexu-io/open-design/blob/cf58d3857424853f2307c92566c48cdd314c2c12/README.md) · cf58d38574 | [open-design-v0.27.4](https://github.com/nexu-io/open-design/releases/tag/open-design-v0.27.4) | Apache-2.0 | Source only | **Defer**. Agent workspace can compare iterations and invite feedback. Templates carry separate licenses and model routing needs review. No measured advantage over local HTML for six views. |
| [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills/blob/10b1e077b1f59054af29a3bce87988741f4784e3/README.md) · 10b1e077b1 | [v1.0](https://github.com/google-labs-code/stitch-skills/releases/tag/v1.0) | Apache-2.0 | Source only | **Reject**. Skill workflows depend on authenticated Stitch MCP. No remote project export or third-party credential setup for private workflows. |
| [penpot/penpot](https://github.com/penpot/penpot/blob/9f91f12bbe61a2f40b2fcf50e20975401a5f01ba/README.md) · 9f91f12bbe | [2.20.0](https://github.com/penpot/penpot/releases/tag/2.20.0) | MPL-2.0 | Source only | **Defer**. Collaborative, self-hostable design files could support a human handoff. Hosting and token synchronization would add a second versioned artifact. |
| [penpot/penpot-ai-kit](https://github.com/penpot/penpot-ai-kit/blob/0f0e2b88b02246292f4db8eae8b4ecc42bf2ea9a/README.md) · 0f0e2b88b0 | [v0.7.0](https://github.com/penpot/penpot-ai-kit/releases/tag/v0.7.0) | CC-BY-4.0 | Source only | **Defer**. Penpot MCP workflows can apply component and accessibility guidance to a real file. Depends on the design-file workflow above. |
| [onlook-dev/onlook](https://github.com/onlook-dev/onlook/blob/3bc70ce2e0edb10fb038ef0431919882f42e5a8d/README.md) · 3bc70ce2e0 | [v2.0.2](https://github.com/onlook-dev/onlook/releases/tag/v2.0.2) | Apache-2.0 | Source only | **Defer**. Local visual editor runs the real app and edits code. Promising for page composition. Live source changes still need isolated diffs and role fixtures. |

## React foundations and design specifications

| Source · commit | Release | License | Execution | Decision and finding |
|---|---|---|---|---|
| [meta/astryx](https://github.com/meta/astryx/blob/d9598c8bca60a8d3a7cfdefbc7e092078c37c087/README.md) · d9598c8bca | [v0.7.28](https://github.com/meta/astryx/releases/tag/v0.7.28) | MIT | Installed, built, Chrome trial | **Baseline**. React 19 and StyleX fit the installed stack. One Badge consumes shared styles. Native wrapping control wins the narrow stress case below. Defer wider rollout. |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui/blob/b19754fa65a9b47d361d1c4c3d4167505fdaf41c/README.md) · b19754fa65 | [shadcn@4.24.1](https://github.com/shadcn-ui/ui/releases/tag/shadcn%404.24.1) | MIT | Source only | **Defer**. Editable source offers granular styling. Each generated primitive adds review and upgrade ownership. A passive label needs no generated behavior. |
| [mantinedev/mantine](https://github.com/mantinedev/mantine/blob/5630fbd5433ff6fd6d0c8897b5197c220bf8c0e3/README.md) · 5630fbd543 | [9.9.1](https://github.com/mantinedev/mantine/releases/tag/9.9.1) | MIT | Source only | **Defer**. Core, forms and hooks could speed up complex forms. Existing native fields, server errors and modal focus already have integration tests. No measured bundle win. |
| [chakra-ui/chakra-ui](https://github.com/chakra-ui/chakra-ui/blob/c47f007aff48027c1846c385f898a332ecf289bc/README.md) · c47f007aff | [@chakra-ui/react@3.38.0](https://github.com/chakra-ui/chakra-ui/releases/tag/%40chakra-ui%2Freact%403.38.0) | MIT | Source only | **Defer**. Accessible primitives support custom themes. Emotion and provider changes need a separate SSR and focus evaluation. No second styling runtime for a status label. |
| [ant-design/ant-design](https://github.com/ant-design/ant-design/blob/91577df9e828e076122cba89bccd28ee2dda8635/README.md) · 91577df9e8 | [6.7.4](https://github.com/ant-design/ant-design/releases/tag/6.7.4) | MIT | Source only | **Reject**. Enterprise tables and forms suit dense records. Responsive ledger rows must keep exact values. A wholesale restyle and independent keyboard audit outweigh benefits here. |
| [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md/blob/f263c872e7ca1d41581cfee762df0017ce9018cc/README.md) · f263c872e7 | — | MIT | Source only | **Reference**. Existing site analyses show how to record palette, typography and constraints. Keep a project-specific specification and avoid importing any brand. |

## Reference discovery

| Source · commit | Release | License | Execution | Decision and finding |
|---|---|---|---|---|
| [uxkin/agent](https://github.com/uxkin/agent/blob/c9425694cbf77ca13c067ae100a34eeec5a2856e/README.md) · c9425694cb | [v1.3.0](https://github.com/uxkin/agent/releases/tag/v1.3.0) | MIT | Source only | **Defer**. Flow and design-system search might extend mobile references. Separate service terms govern the catalog. Existing MCPs returned results without new installation. |

## Verification

| Source · commit | Release | License | Execution | Decision and finding |
|---|---|---|---|---|
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/README.md) · 18e8440f8e | [agent-skills-18e8440f8…](https://github.com/vercel-labs/agent-skills/releases/tag/agent-skills-18e8440f8e9eebe072fe1617bf19af957e942a97) | MIT per README | Source only | **Reference**. React performance and web guideline reviews are useful prompts for hydration and labels. Deployed metrics and third-party analytics access are out of scope. |
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp/blob/8725bb0ab6791d126c60561ba9c78b2782fe7779/README.md) · 8725bb0ab6 | [v0.0.88](https://github.com/microsoft/playwright-mcp/releases/tag/v0.0.88) | Apache-2.0 | Source only | **Defer**. Accessibility tree snapshots aid exploration. Versioned test scripts already reproduce the keyboard and dialog paths without another server. |
| [dequelabs/axe-core](https://github.com/dequelabs/axe-core/blob/a2d21d2becd4d3c6fe391b5b54f48b71119e744d/README.md) · a2d21d2bec | [v4.14.1](https://github.com/dequelabs/axe-core/releases/tag/v4.14.1) | MPL-2.0 | Installed, Chrome scan | **Adopt**. Playwright adapter evaluates rendered DOM for tagged accessibility failures. Combine with focus return, clipping and comprehension checks. An empty finding set cannot clear those. |
| [storybookjs/storybook](https://github.com/storybookjs/storybook/blob/e565665ed64a56f8be57787cf700d3ad78e44917/README.md) · e565665ed6 | [v10.6.11](https://github.com/storybookjs/storybook/releases/tag/v10.6.11) | MIT | Source only | **Defer**. Isolated state stories suit a larger primitive library. A separate build would duplicate fixture setup and cannot cover API authorization alone. |

## Benchmark methods

| Source · commit | Release | License | Execution | Decision and finding |
|---|---|---|---|---|
| [WebPAI/DesignBench](https://github.com/WebPAI/DesignBench/blob/a1e58d66ecbf1f77848bc5529ee7bbbe33bc25ba/README.md) · a1e58d66ec | — | Unspecified | Source only | **Reference**. Separate generation, editing and repair evidence. Recheck after fixing a named screen defect. No assets imported due to unclear reuse terms. |
| [NoviScl/Design2Code](https://github.com/NoviScl/Design2Code/blob/7a575e4c33f417c4be5c64072b8f5798de0d0f99/README.md) · 7a575e4c33 | — | MIT file, README restricts research use | Source only | **Reference**. Separate block placement, text and color review. Close pixel similarity to Astryx would penalize deliberate redesign. Use no benchmark data or model. |

[UI-Bench v3](https://arxiv.org/abs/2508.20410v3) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for the paper. **Reference, paper only.** It uses expert pairwise preferences and models uncertainty. For GuildFlow compare equivalent views side by side, explain dissent, then check whether operational evidence supports each preference. An agent score has no human rater population or calibrated confidence interval. No published leaderboard scores enter the GuildFlow rubric.

## Existing reference services

All three hosted MCPs were queried with generic descriptions on the inspection date. No server build identifiers or open licenses for the hosted catalogs were established. Use provider terms and link to references. No new MCP was installed.

| Service | Actual query and response | Decision |
|---|---|---|
| [Refcat](https://refcat.app/en/guides/mcp) | search_screens for invoice payments yielded Acctual invoice detail and draft, unpaid, paid text. Agreement approval returned Optimal Workshop participant agreement, Remote contract signing and Contractbook approval. Results were locked. | Adopt for vocabulary only. Distinguish proposal approval from binding signature. No claim of inspecting locked images. |
| [Inspo](https://inspomcp.dev/mcp) | search_screens on collaborative project management returned [Superlist](https://www.superlist.com). Searching version history led with Babbel. | Adopt for public composition only. Search relevance was poor for internal version controls. |
| [UI by Made Good Designs](https://madegooddesigns.com/design-mcp-server/) | search_ui_screens for financial dashboard returned three results including [Atlas](https://madegooddesigns.com/inspiration/ui/financial-advisor-website-atlas-web-corporate-75191d3a00b5?utm_source=mcp&utm_medium=referral&utm_campaign=search_ui_screens&utm_content=codex) and [Tallyfold](https://madegooddesigns.com/inspiration/ui/dashboard-web-minimal-17372874609b?utm_source=mcp&utm_medium=referral&utm_campaign=search_ui_screens&utm_content=codex). | Adopt the next-step prompt as a discussion point. Revenue charts would imply historical data beyond a settlement snapshot. These are design examples, not user research. |

## Foundation experiment

The [earlier build inventory](../astryx/ASTRYX_INTEGRATION_REPORT.md) grew by 521,604 raw bytes across the UI change. For attribution, read each installed export in layout order with Node 22.14.0 via `fs.readFileSync(require.resolve(specifier))`. Compare Buffer length and `zlib.gzipSync(buffer).length`.

| Export | Raw bytes | gzip bytes |
|---|---:|---:|
| @astryxdesign/core/reset.css | 11,928 | 3,928 |
| @astryxdesign/core/astryx.css | 341,048 | 52,729 |
| @astryxdesign/theme-neutral/theme.css | 44,062 | 5,273 |
| All three concatenated without separators | 397,038 | 61,957 |

This measures stylesheet inputs only. Next processing, JS and network compression affect the shipped delta. The single Badge uses prebuilt shared styles, so importing just the component does not remove those inputs.

Chrome 159.0.8154.59, 320 × 780, same synthetic labels and container widths. The first arm reproduces the installed dark neutral Theme and Badge via React server rendering. The second uses one styled span. The metric is the largest positive difference between scroll and client width among measured wrappers and descendants. Widths represent component constraints. The 64-character unbroken label is an artificial stress test beyond known status enums.

| Width | Astryx excess px for SUBMITTED / SOURCE VERIFIED / 64 A | Native excess px | Native heights px |
|---:|---|---|---|
| 288 | 0 / 0 / 244 | 0 / 0 / 0 | 26 / 26 / 63 |
| 160 | 0 / 0 / 372 | 0 / 0 / 0 | 26 / 26 / 99 |
| 112 | 0 / 2 / 420 | 0 / 0 / 0 | 26 / 44 / 154 |

Astryx remained 24px high. Wrapping preserved text at the expense of extra height. Keep labels outside fixed-height rows. This micro-test compares two concrete styles and default fonts under isolation, not accessibility across whole libraries or proof of a defect in the full Astryx workspace.

<details>
<summary>Reproduce from the isolated Astryx checkout after locked installation, with Chrome available</summary>

Pass the following script to `node --input-type=module` on standard input at the repository root.

```js
import {Theme} from '@astryxdesign/core/theme';
import {Badge} from '@astryxdesign/core/Badge';
import {neutralTheme} from '@astryxdesign/theme-neutral/built';
import {createElement as h} from 'react';
import {renderToStaticMarkup as render} from 'react-dom/server';
import {chromium} from '@playwright/test';
import {readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const css=['@astryxdesign/core/reset.css','@astryxdesign/core/astryx.css','@astryxdesign/theme-neutral/theme.css'].map(f=>readFileSync(require.resolve(f),'utf8')).join('\n');
const browser=await chromium.launch({channel:'chrome'});
console.log(browser.version());
const statuses=['SUBMITTED','SOURCE VERIFIED','A'.repeat(64)];
const page=await browser.newPage({viewport:{width:320,height:780}});
for(const width of [288,160,112]){
  for (const arm of ['astryx','native']){
    const content=statuses.map(label=>'<div class="record-state">'+(arm==='astryx'?render(h(Theme,{theme:neutralTheme,mode:'dark'},h(Badge,{label}))):'<span>'+label+'</span>')+'</div>').join('');
    const sheet=arm==='astryx'?css:'.record-state span{display:inline-block;max-width:100%;box-sizing:border-box;overflow-wrap:anywhere;padding:4px 8px;background:#182533;color:white;font:600 14px/1.3 Arial}';
    await page.setContent('<!doctype html><html lang="en"><style>'+sheet+' .record-state{flex:none;max-width:100%}</style><body><main style="width:'+width+'px">'+content+'</main></body></html>');
    console.log(arm,width,await page.evaluate(()=>Array.from(document.querySelectorAll('.record-state'),el=>[el.clientHeight,Math.max(...[el,...el.querySelectorAll('*')].filter(n=>n.clientWidth>0).map(n=>n.scrollWidth-n.clientWidth))])));
  }
}
await browser.close();
```

</details>
