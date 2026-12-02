// Browser navigation regression with API/OAuth fixtures; no real consent or tokens.
const assert = require("node:assert/strict");
const path = require("node:path");
const fs = require("node:fs");
const { chromium } = require(path.join(process.env.GUILDFLOW_BUILD, "node_modules/playwright"));
let phase = "launch";

(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  const results = [];
  try {
    for (const rejected of [false, true]) {
      const context = await browser.newContext();
      const page = await context.newPage();
      const errors = [];
      page.on("pageerror", error => { errors.push("PAGE_ERROR"); console.error("FIXTURE_PAGE_ERROR: " + error.name); });
      const userId = "00000000-0000-4000-8000-000000000001";
      const projectId = "00000000-0000-4000-8000-000000000002";
      const wallet = "0x" + "11".repeat(20);
      const project = { id: projectId, guildId: userId, name: "OAuth regression fixture",
        chainId: 44005, chainProjectId: null, registry: null, escrow: null, token: null,
        status: "DRAFT", leadUserId: userId, activeVersion: "0",
        parties: [{ userId, walletAddress: wallet, role: "CONTRIBUTOR" }] };
      let requests = 0;
      await page.route("**/api/v1/**", async route => {
        const endpoint = new URL(route.request().url()).pathname.slice(7);
        let body = { items: [], nextCursor: null };
        let status = 200;
        if (endpoint === "/me") body = { user: { id: userId, email: "fixture@example.com", displayName: "Fixture" }, wallets: [], csrfToken: "fixture-not-a-secret" };
        else if (endpoint === "/projects") body = { items: [project], nextCursor: null };
        else if (endpoint === "/projects/" + projectId) body = project;
        else if (endpoint.endsWith("/settlement")) body = { milestones: [], summary: { budget: "0", paid: "0", refunded: "0", outstanding: "0" }, chainId: 44005 };
        else if (endpoint.endsWith("/sync")) body = { status: "UNINDEXED", reorgCount: 0, missingManifestVersions: [] };
        else if (endpoint.endsWith("/integrations/github/authorize")) {
          requests++;
          assert.equal(route.request().method(), "POST");
          assert.deepEqual(route.request().postDataJSON(), { installationId: 187102220, repositoryId: 1476520714 });
          status = rejected ? 403 : 200;
          body = rejected ? { message: "Fixture repository authorization denied." } : {
            authorizationURL: "https://github.com/login/oauth/authorize?state=fixture-not-real",
            expiresAt: "2030-01-01T00:00:00Z",
          };
        }
        await route.fulfill({ status, contentType: "application/json", body: JSON.stringify(body) });
      });
      await page.route("https://github.com/**", route => route.fulfill({ contentType: "text/html", body: "Fixture OAuth destination; no network request sent to GitHub." }));
      phase = "open fixture application";
      await page.goto("http://localhost:3001");
      phase = "select fixture project";
      await page.locator(".project-picker select").selectOption(projectId);
      await page.waitForTimeout(300);
      phase = "open integration settings";
      await page.locator("nav").getByRole("button", { name: "Settings & integrations", exact: true }).click();
      await page.getByLabel("Installation numeric ID").fill("187102220");
      await page.getByLabel("Repository numeric ID").fill("1476520714");
      const form = page.getByRole("heading", { name: "Authorize an installed repository" }).locator("..");
      phase = "submit repository grant";
      await form.getByRole("button", { name: "Save", exact: true }).click();
      phase = rejected ? "check denied authorization" : "check OAuth redirect";
      if (rejected) {
        await page.getByText("Fixture repository authorization denied.", { exact: false }).waitFor();
        assert(new URL(page.url()).hostname === "localhost");
      } else {
        await page.waitForURL("https://github.com/login/oauth/authorize?state=fixture-not-real");
      }
      assert.equal(requests, 1);
      assert.deepEqual(errors, []);
      results.push({ scenario: rejected ? "403 stays on form with error" : "success navigates to returned OAuth URL", status: "PASS" });
      await context.close();
    }
    const report = { kind: "FIXTURE_BROWSER_OAUTH_REDIRECT", results, realOAuthGrantVerified: false, transactionsSent: 0 };
    fs.writeFileSync("docs/testing/github-oauth-redirect-results.json", JSON.stringify(report, null, 2) + "\n");
    console.log(JSON.stringify(report));
  } finally { await browser.close(); }
})().catch(() => { console.error("OAUTH_REDIRECT_REGRESSION_FAILED at " + phase + "; exception headers suppressed."); process.exitCode = 1; });
