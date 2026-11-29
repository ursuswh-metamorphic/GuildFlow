const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require(process.env.GUILDFLOW_PLAYWRIGHT || "playwright");
const stage = process.env.GUILDFLOW_BUILD;
const AxeBuilder = require(path.join(stage,"node_modules/@axe-core/playwright")).default;
const { privateKeyToAccount, generatePrivateKey } = require(
  path.join(stage, "node_modules/viem/accounts"),
);
const chainId = Number(process.env.GUILDFLOW_QA_CHAIN_ID || 31337);
const root = path.resolve(process.env.GUILDFLOW_QA_SCREENSHOT_DIR || "docs/design/production/phase3");
fs.mkdirSync(root, { recursive: true });
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  const context = await browser.newContext();
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  let screenshots = 0;
  const audits=[];
  async function shot(name) {
    await page.evaluate(() => document.fonts.ready);
    const result=await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21aa"]).analyze();
    audits.push({screen:name,violations:result.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.length}))});
    assert.deepEqual(result.violations,[],name+" accessibility");
    await page.screenshot({
      path: path.join(root, name + ".png"),
      fullPage: true,
    });
    screenshots++;
  }
  async function nav(label) {
    if (await page.getByRole("button", { name: "Menu ☰" }).isVisible()) {
      const menu = page.getByRole("button", { name: "Menu ☰" });
      if ((await menu.getAttribute("aria-expanded")) === "false")
        await menu.click();
    }
    await page
      .locator("nav")
      .getByRole("button", { name: label, exact: true })
      .click();
  }
  const wallet = privateKeyToAccount(generatePrivateKey());
  await page.exposeFunction("walletRPC", async ({ method, params }) => {
    if (method === "eth_requestAccounts") return [wallet.address];
    if (method === "eth_chainId") return "0x" + chainId.toString(16);
    if (method === "personal_sign")
      return wallet.signMessage({ message: { raw: params[0] } });
    throw Error("Unexpected wallet operation " + method);
  });
  await page.addInitScript(() => {
    window.ethereum = { request: (args) => window.walletRPC(args) };
  });
  try {
    await page.goto("http://localhost:3000");
    await page
      .getByRole("heading", { name: "An assembly for independent work." })
      .waitFor();
    for (const [w, h] of [
      [1440, 900],
      [768, 1024],
      [390, 844],
    ]) {
      await page.setViewportSize({ width: w, height: h });
      await shot("landing-" + w);
      assert.equal(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        true,
      );
    }
    await page.setViewportSize({ width: 1440, height: 900 });
    const email = "frontend-" + Date.now() + "@example.com";
    await page.getByLabel("Email address").fill(email);
    await page.getByRole("button", { name: "Send link", exact: true }).click();
    await page
      .getByText("Check your inbox for a one-time sign-in link.")
      .waitFor();
    const mails = await (
      await fetch("http://localhost:18025/api/v1/messages")
    ).json();
    let token;
    for (const m of mails.messages) {
      const body = await (
        await fetch("http://localhost:18025/api/v1/message/" + m.ID)
      ).json();
      if (JSON.stringify(body.To).includes(email)) {
        token =
          body.Text.match(/token=([^\s]+)/)?.[1] ||
          body.Text.match(/[A-Za-z0-9_-]{40,}/)?.[0];
        break;
      }
    }
    assert(token, "Local SMTP token delivered");
    await page
      .getByLabel("One-time token from your email")
      .fill(decodeURIComponent(token));
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page
      .getByRole("heading", { name: "Dispatch board", exact: true })
      .waitFor();
    await nav("Settings & integrations");
    await page.getByLabel("Network").selectOption(String(chainId));
    await page.getByRole("button", { name: "Request challenge" }).click();
    await page.getByRole("button", { name: "Sign binding challenge" }).click();
    await page.getByText("Wallet binding verified.").waitFor();
    await page
      .getByLabel("Guild name", { exact: true })
      .fill("Frontend QA Studio");
    await page
      .getByRole("button", { name: "Save", exact: true })
      .first()
      .click();
    await page.getByText("Frontend QA Studio · admin").waitFor();
    await page.getByText("Frontend QA Studio · admin").click();
    await page
      .getByLabel("Project name", { exact: true })
      .fill("Frontend QA Field Atlas");
    const projectForm = page
      .getByRole("heading", { name: "Start a project", exact: true })
      .locator("..");
    await projectForm.getByLabel("Chain ID", {exact:true}).fill(String(chainId));
    await projectForm
      .getByRole("button", { name: "Save", exact: true })
      .click();
    await page
      .locator(".project-picker select")
      .selectOption({ label: "Frontend QA Field Atlas" });
    await page.getByText(`Lead · CONTRIBUTOR · Chain ${chainId}`).waitFor();
    for (const [w, h] of [
      [1440, 900],
      [768, 1024],
      [390, 844],
    ]) {
      await page.setViewportSize({ width: w, height: h });
      for (const label of [
        "Workspace",
        "Project & milestones",
        "Agreement center",
        "Evidence center",
        "Escrow ledger",
        "Resolution file",
        "Settings & integrations",
      ]) {
        await nav(label);
        await page.waitForTimeout(200);
        assert.equal(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
          true,
          label + " overflow " + w,
        );
        await shot(label.toLowerCase().replaceAll(/[^a-z]+/g, "-") + "-" + w);
      }
    }
    await page.reload();
    await page
      .getByRole("heading", { name: "Dispatch board", exact: true })
      .waitFor();
    await nav("Settings & integrations");
    await page
      .getByRole("button", { name: "Sign out of this session", exact: true })
      .click();
    await page
      .getByRole("heading", { name: "An assembly for independent work." })
      .waitFor();
    assert.deepEqual(errors, []);
    fs.writeFileSync(path.join(root,"accessibility.json"),JSON.stringify(audits,null,2)+"\n");
    console.log(
      JSON.stringify({
        screenshots,
        pageErrors: errors.length,
        realSMTP: true,
        realSession: true,
        realWalletBinding: true,
        realGuild: true,
        realProject: true,
        sessionReload: true,
        logout: true,
      }),
    );
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
