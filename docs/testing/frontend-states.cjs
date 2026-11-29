const fs = require("node:fs"),
  path = require("node:path"),
  assert = require("node:assert/strict");
const { chromium } = require(process.env.GUILDFLOW_PLAYWRIGHT || "playwright");
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  const context = await browser.newContext();
  const page = await context.newPage();
  const out = path.resolve("docs/design/production");
  try {
    await page.route("**/api/v1/me", async (route) => {
      await new Promise((r) => setTimeout(r, 3000));
      await route.fulfill({
        status: 503,
        contentType: "application/json",
        body: JSON.stringify({
          message: "Session service unavailable. Retry.",
        }),
      });
    });
    await page.goto("http://localhost:3000");
    await page
      .getByRole("status")
      .getByText("Checking your session…")
      .waitFor();
    await page.screenshot({ path: path.join(out, "session-loading.png") });
    await page
      .getByRole("alert")
      .getByText("Session service unavailable. Retry.")
      .waitFor();
    assert.equal(
      await page.getByRole("button", { name: "Approve in wallet" }).count(),
      0,
    );
    await page.screenshot({
      path: path.join(out, "session-error.png"),
      fullPage: true,
    });
    await page.unroute("**/api/v1/me");
    await page.reload();
    await page
      .getByRole("heading", { name: "An assembly for independent work." })
      .waitFor();
    console.log(
      "Injected session outage: loading, failure, disabled wallet actions and recovery passed.",
    );
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
