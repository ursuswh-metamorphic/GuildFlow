// Actual Aevum state displayed through the running Modern Guild web/API services.
// Read-only browser actions; no wallet injection, signing, broadcast or saved session state.
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const {chromium} = require(process.env.GUILDFLOW_PLAYWRIGHT || "playwright");
const AxeBuilder = require(path.join(process.env.GUILDFLOW_BUILD, "node_modules/@axe-core/playwright")).default;
const run = JSON.parse(fs.readFileSync("docs/testing/aevum-live.json", "utf8"));
const githubMode = process.env.GUILDFLOW_QA_GITHUB === "1";
assert.equal(run.status, "PASS");
(async () => {
  const browser = await chromium.launch({channel: "chrome"});
  const results = [];
  try {
    for (const role of githubMode ? ["contributor-1-lead"] : ["client", "resolver"]) {
      const context = await browser.newContext();
      const page = await context.newPage();
      const errors = [];
      page.on("pageerror", error => errors.push(error.message));
      const email = `aevum-${role}-${run.runId}@example.com`;
      const headers = {Origin: "http://localhost:3000"};
      let response = await context.request.post("http://localhost:3000/api/v1/auth/login-request", {headers, data: {email}});
      assert(response.ok());
      const inbox = await (await fetch("http://127.0.0.1:18025/api/v1/messages")).json();
      let token;
      for (const message of inbox.messages) {
        if (message.Subject === "GuildFlow sign-in code" && message.To.some(a => a.Address.toLowerCase() === email)) {
          const detail = await (await fetch("http://127.0.0.1:18025/api/v1/message/" + message.ID)).json();
          token = detail.Text.replaceAll("\r\n", "\n").match(/\n\n([A-Za-z0-9_-]{43})\n\n/)?.[1];
          if (token) break;
        }
      }
      assert(token);
      response = await context.request.post("http://localhost:3000/api/v1/auth/login-verify", {headers, data: {token}});
      assert(response.ok());
      const session = await response.json();
      response = await context.request.get(`http://localhost:3000/api/v1/projects/${run.projectId}/settlement`);
      assert(response.ok());
      const settlement = await response.json();
      assert.equal(settlement.chainId, 44005);
      assert.deepEqual(settlement.summary, {budget: "2000000", outstanding: "0", paid: "1600000", refunded: "400000"});
      await page.goto("http://localhost:3000");
      await page.locator(".project-picker select").selectOption(run.projectId);
      await page.locator(".role-line").waitFor();
      await page.locator("nav").getByRole("button", {name: githubMode ? "Evidence center" : role === "client" ? "Escrow ledger" : "Resolution file", exact: true}).click();
      if (githubMode) {
        await page.getByLabel("Provenance filter").selectOption("SOURCE_VERIFIED");
        await page.getByRole("button", {name: /Actual authenticated synthetic PR readback/}).click();
        await page.getByRole("button", {name: "Inspect batch proofs", exact: true}).click();
        await page.getByText(/Batch .*CONFIRMED/).waitFor();
        await page.getByRole("button", {name: "Verify inclusion and anchor", exact: true}).click();
        await page.getByText(/Integrity true.*anchor confirmed true/).waitFor();
      } else if (role === "client") {
        await page.getByText(/Funded under v1.*2\.000000 tUSD8/).waitFor();
        await page.getByText(/Paid 0\.300000.*refunded 0\.400000 tUSD8/).waitFor();
      } else {
        await page.getByRole("heading", {name: "SETTLED", exact: true}).waitFor();
        await page.getByText("0.400000 tUSD8", {exact: true}).first().waitFor();
      }
      for (const [width, height] of [[1440, 900], [768, 1024], [390, 844]]) {
        await page.setViewportSize({width, height});
        await page.evaluate(() => document.fonts.ready);
        const axe = await new AxeBuilder({page}).withTags(["wcag2a", "wcag2aa", "wcag21aa"]).analyze();
        assert.deepEqual(axe.violations, []);
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        const screenshot = `docs/design/production/aevum-${role}-${width}.png`;
        await page.screenshot({path: path.resolve(screenshot), fullPage: true});
        results.push({role, width, screenshot, axeViolations: 0, horizontalOverflow: false});
      }
      assert.deepEqual(errors, []);
      await context.request.post("http://localhost:3000/api/v1/auth/logout", {headers: {...headers, "X-CSRF-Token": session.csrfToken}});
      await context.close();
    }
    const report = {status: "PASS", chainId: 44005, projectId: run.projectId, actualPublicState: true,
      screenshots: results, pageErrors: 0, transactionsSent: 0,
      limitation: "Real authenticated read-only browser state; no MetaMask extension signing/rejection tested."};
    fs.writeFileSync(githubMode ? "docs/testing/github-anchor-browser-read.json" : "docs/testing/aevum-browser-read.json", JSON.stringify(report, null, 2) + "\n");
    console.log(JSON.stringify({status: "PASS", chainId: 44005, screenshots: results.length, axeViolations: 0, pageErrors: 0, transactionsSent: 0}));
  } finally { await browser.close(); }
})().catch(() => { console.error("READ_ONLY_BROWSER_CHECK_FAILED; request headers suppressed."); process.exitCode = 1; });
