const path = require("node:path"),
  assert = require("node:assert/strict");
const { chromium } = require(process.env.GUILDFLOW_PLAYWRIGHT || "playwright");
const AxeBuilder = require(
  path.join(process.env.GUILDFLOW_BUILD, "node_modules/@axe-core/playwright"),
).default;
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  try {
    const context = await browser.newContext();
    const page = await context.newPage();
    await page.goto("http://localhost:3000");
    await page
      .getByRole("heading", { name: "An assembly for independent work." })
      .waitFor();
    await page.getByRole("link", { name: "Skip to content" }).focus();
    await page.keyboard.press("Enter");
    assert.equal(await page.locator(":focus").getAttribute("id"), "main");
    const result = await new AxeBuilder({ page })
      .exclude("nextjs-portal")
      .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
      .analyze();
    console.log(
      JSON.stringify({
        violations: result.violations.map((v) => ({
          id: v.id,
          impact: v.impact,
          nodes: v.nodes.length,
        })),
        passes: result.passes.length,
      }),
    );
    assert.deepEqual(result.violations, []);
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
