const fs = require("node:fs"),
  path = require("node:path"),
  assert = require("node:assert/strict");
const { chromium } = require(process.env.GUILDFLOW_PLAYWRIGHT || "playwright");
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  const context = await browser.newContext();
  const page = await context.newPage();
  const email = process.env.GUILDFLOW_QA_CLIENT_EMAIL;
  const project = JSON.parse(
    fs.readFileSync("docs/testing/frontend-chain.json", "utf8"),
  ).projectId;
  try {
    let r = await context.request.post(
      "http://localhost:3000/api/v1/auth/login-request",
      { headers: { Origin: "http://localhost:3000" }, data: { email } },
    );
    assert(r.ok());
    let token;
    const inbox = await (
      await fetch("http://localhost:18025/api/v1/messages")
    ).json();
    for (const m of inbox.messages) {
      const b = await (
        await fetch("http://localhost:18025/api/v1/message/" + m.ID)
      ).json();
      if (JSON.stringify(b.To).includes(email)) {
        token =
          b.Text.match(/token=([^\s]+)/)?.[1] ||
          b.Text.match(/[A-Za-z0-9_-]{40,}/)?.[0];
        break;
      }
    }
    r = await context.request.post(
      "http://localhost:3000/api/v1/auth/login-verify",
      {
        headers: { Origin: "http://localhost:3000" },
        data: { token: decodeURIComponent(token) },
      },
    );
    assert(r.ok());
    await page.goto("http://localhost:3000");
    await page.locator(".project-picker select").selectOption(project);
    await page.locator(".role-line").waitFor();
    await page
      .locator("nav")
      .getByRole("button", { name: "Escrow ledger", exact: true })
      .click();
    const recover = page
      .getByRole("heading", { name: "Recover an existing wallet request" })
      .locator("..");
    await recover
      .getByLabel("Intent ID", { exact: true })
      .fill(process.env.GUILDFLOW_QA_INTENT);
    await recover.getByRole("button", { name: "Read verified status" }).click();
    await page
      .getByRole("dialog")
      .getByText("CONFIRMED", { exact: true })
      .waitFor();
    await page
      .locator(".confirmation-summary")
      .getByText("1.000000 tUSD8", { exact: true })
      .waitFor();
    assert.equal(
      await page
        .getByRole("button", { name: "Approve in wallet", exact: true })
        .count(),
      0,
    );
    for (const [w, h] of [
      [1440, 900],
      [768, 1024],
      [390, 844],
    ]) {
      await page.setViewportSize({ width: w, height: h });
      await page.getByRole("dialog").evaluate((el) => (el.scrollTop = 0));
      await page.screenshot({
        path: path.resolve(
          "docs/design/production/payment-review-" + w + ".png",
        ),
      });
    }
    await page.keyboard.press("Escape");
    assert.equal(await page.getByRole("dialog").count(), 0);
    console.log(
      "Confirmed request recovery, exact share review, 3 dialog sizes and Escape passed.",
    );
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
