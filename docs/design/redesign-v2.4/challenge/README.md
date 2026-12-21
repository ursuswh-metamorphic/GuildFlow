# Refresh in the mobile header

Run `node docs/design/redesign-v2.4/challenge/demo.mjs` from the repo root against port 3197. Chrome uses the synthetic CLIENT routes from scripts/visual24.mjs. This experiment moves the existing DOM button before Menu and injects CSS at 320px. The app remains untouched.

## Reflection

1. I expected the header to have room for Refresh beside Menu.
2. I retained both icon and caption and gave the native select the full content width.
3. I compared the review and bound images and captured Overview and Funds using Playwright at 320 × 740.
4. Both views show Northstar in full. The shortcuts still begin at 144.8px. The 14px caption has 5px vertical and 6px horizontal padding inside a 65 × 44px target.
5. Refresh now looks like an app-wide action. The header feels crowded.
6. My first 10px header inset wrapped Menu and added 51px. A 7px inset and 5px gap kept all three items on one line.
7. Users could mistake Refresh for a whole-page reload. Test whether they associate it with project data.
8. The bound example demonstrates how narrowing the field adds an extra disclosure. This trial preserves the existing disclosure for longer names.
9. A production implementation should render the control in React at the appropriate breakpoint and preserve a single focusable instance.
10. Tab order passed from brand through Refresh and Menu to project. Axe returned zero WCAG 2.0/2.1 A/AA violations on both screens. Larger text, other engines, assistive technology and refresh activation remain untested.
