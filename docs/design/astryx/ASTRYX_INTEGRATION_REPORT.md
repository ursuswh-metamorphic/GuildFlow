# Astryx integration report

## Provenance and version choices

Reviewed the [official repository and README](https://github.com/meta/astryx), [documentation](https://astryx.atmeta.com/), installed Core README Next.js section and package exports. npm view and npm ls in the web workspace confirmed Core, CLI and Theme Neutral 0.7.28, StyleX 0.19.2. All four declare MIT. Core requires React and React DOM >=19 and StyleX ^0.19.0. Theme Neutral peers with matching Core. CLI requires Node >=22.13.0. Tested Node 22.14.0, npm 10.9.2, React 19.3.1 and Next 16.4.6. The npm monorepo and single lockfile remain in place.

Installation after the baseline build used the following commands in the isolated worktree.

```sh
npm ci --ignore-scripts --prefer-offline --no-audit --no-fund
npm install --ignore-scripts -E -w @guildflow/web @astryxdesign/core@0.7.28 @astryxdesign/theme-neutral@0.7.28 @stylexjs/stylex@0.19.2
npm install --ignore-scripts -DE -w @guildflow/web @astryxdesign/cli@0.7.28
npm run astryx -w @guildflow/web -- component Badge
npm run astryx:doctor -w @guildflow/web
```

The initial install added 118 packages. Runtime additions added 9, then the dev CLI added 139 and changed 2. npm audited 270 packages with zero reported vulnerabilities. This is a dependency expansion, especially for development. Inspected Core and CLI postinstall scripts for setup guidance. Local installation suppressed lifecycle scripts. npm ls also listed extraneous optional emnapi and sharp-wasm32 entries on Windows. No global installation. The Windows shim resolves directly to @astryxdesign/cli/clients/cli/bin/astryx.mjs, verified against its package bin declaration. No unscoped npm package was installed or fetched.

## CLI and runtime

- [CLI excerpts](cli.txt) record help, JSON manifest, component list, dashboard search, layout, token and theme docs, template list, build, Button, Badge, getting started and initial diagnostics. The project collaboration workspace build query returned a build kit. CLI init --agent-docs-path test-results/guide.md wrote an isolated guide reporting 179 components. Reviewed the generated markers. GuildFlow AGENTS.md and CLAUDE.md remain untouched.
- Before integration, doctor failed its built-usage check. The first TypeScript check also rejected the uppercase Theme subpath. Used the documented lowercase theme export. On Windows, passing --built through npm run stripped the option. The dedicated script above avoids that ambiguity. Final doctor --built apps/web returned 0, verified styles, theme, versions, and six imports across the checked source. It warns about missing generated agent markers and 789 styling or replacement suggestions. The workspace script in the first build also questioned the Windows shim. These are diagnostics, not 789 failed application tests.
- Import reset, Core CSS and Neutral theme CSS in that order before GuildFlow styles. Keep the approved local typefaces instead of importing a new font family. Root layout remains a server component. The client dispatch module uses the built dark Theme scoped to Badge for agreement and tranche states. Navigation, data grids, forms and custody-sensitive dialogs retain the existing application semantics. The overall theme, survey print and role-specific hierarchy use GuildFlow tokens. No runtime theme generator or Babel conversion.
- The sum of files directly under apps/web/.next/static/chunks grew from 902,461 to 1,424,065 bytes (+521,604). This includes the whole UI delta and prebuilt CSS. It is an uncompressed build inventory, not initial network transfer. Limit further component adoption until the CSS cost is profiled. No user latency study.
- [Storybook](https://astryx.atmeta.com/storybook/) loaded its mounted error alert story with one console warning. [Sandbox](https://astryx.atmeta.com/sandbox/) exposed skip navigation and theme controls with one console error. No external app was installed or published.
