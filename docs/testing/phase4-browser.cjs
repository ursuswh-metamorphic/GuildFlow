// Actual local services for discussion/unavailable-provider flow.
// A separate render-only interception exercises AI UI using conspicuously labelled fixtures.
// It is not a real LLM demo, simulated human consent, or MetaMask evidence.
const fs = require("node:fs"),
  path = require("node:path"),
  assert = require("node:assert/strict");
const stage = path.join(
  process.env.LOCALAPPDATA,
  "Temp/GuildFlow-phase4-20261209/node",
);
const { chromium } = require(path.join(stage, "node_modules/playwright"));
const AxeBuilder = require(
  path.join(stage, "node_modules/@axe-core/playwright"),
).default;
const origin = "http://localhost:3001",
  mailpit = "http://127.0.0.1:28025";
const output = "docs/design/phase4";
fs.mkdirSync(output, { recursive: true });
const report = {
  kind: "REAL_SERVICES_WITH_SEPARATE_RENDER_FIXTURES",
  origin,
  realModel: false,
  walletRequests: 0,
  broadcasts: 0,
  screens: [],
  pageErrors: [],
};
(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  const context = await browser.newContext();
  const page = await context.newPage();
  page.on("pageerror", (e) => report.pageErrors.push(e.message));
  const live = JSON.parse(
    fs.readFileSync("docs/testing/aevum-live.json", "utf8"),
  );
  let session;
  try {
    assert.equal(
      (
        await context.request.get(
          origin +
            "/api/v1/projects/7ef0a3c1-6cb9-4920-b920-f957b51b782f/intelligence",
        )
      ).status(),
      401,
    );
    const email = `aevum-client-${live.runId}@example.com`;
    const headers = { Origin: origin };
    const requested = await context.request.post(
      origin + "/api/v1/auth/login-request",
      { headers, data: { email } },
    );
    assert.equal(requested.status(), 202);
    let token;
    for (let attempt = 0; attempt < 20 && !token; attempt++) {
      const inbox = await (await fetch(mailpit + "/api/v1/messages")).json();
      for (const row of inbox.messages) {
        if (
          row.Subject !== "GuildFlow sign-in code" ||
          !row.To.some((a) => a.Address.toLowerCase() === email)
        )
          continue;
        const body = await (
          await fetch(mailpit + "/api/v1/message/" + row.ID)
        ).json();
        token = body.Text.replaceAll("\r\n", "\n").match(
          /\n\n([A-Za-z0-9_-]{43})\n\n/,
        )?.[1];
        if (token) break;
      }
      if (!token) await new Promise((resolve) => setTimeout(resolve, 100));
    }
    assert(
      token,
      "Real local SMTP delivered the synthetic client's login token",
    );
    const login = await context.request.post(
      origin + "/api/v1/auth/login-verify",
      { headers, data: { token } },
    );
    assert.equal(login.status(), 200);
    session = await login.json();
    await page.goto(origin);
    await page
      .locator(".project-picker select")
      .selectOption("7ef0a3c1-6cb9-4920-b920-f957b51b782f");
    await page
      .locator("nav")
      .getByRole("button", { name: "Agreement intelligence", exact: true })
      .click();
    await page
      .getByText("Model provider unavailable.", { exact: false })
      .waitFor();
    const title = "Phase 4 browser QA " + Date.now();
    await page.getByLabel("Issue title", { exact: true }).fill(title);
    await page
      .getByRole("button", { name: "Create issue", exact: true })
      .click();
    await page
      .getByRole("option", { name: title, exact: true })
      .waitFor({ state: "attached" });
    await page
      .getByLabel("Your message", { exact: true })
      .fill(
        "Synthetic QA request: add an offline CSV dashboard as new prospective work; keep all funded API terms fixed.",
      );
    await page
      .getByRole("button", { name: "Post to discussion", exact: true })
      .click();
    await page
      .getByText("Synthetic QA request: add an offline CSV dashboard", {
        exact: false,
      })
      .waitFor();
    await page
      .getByRole("button", { name: "Analyze scope and impacts", exact: true })
      .isDisabled()
      .then((v) => assert.equal(v, true));
    await page
      .getByText("Review the context shared with the model", { exact: true })
      .click();
    await page
      .getByRole("button", { name: "Load exact context", exact: true })
      .click();
    await page
      .getByText("Private snapshot withheld; semantic alignment unknown", {
        exact: false,
      })
      .waitFor();
    await page
      .getByText("Review the context shared with the model", { exact: true })
      .click();
    const overview = await (
      await context.request.get(
        origin +
          "/api/v1/projects/7ef0a3c1-6cb9-4920-b920-f957b51b782f/intelligence",
      )
    ).json();
    report.realServices = {
      smtp: true,
      session: true,
      projectACL: true,
      clientDiscussion: true,
      providerUnavailable: true,
      sourcePreview: true,
      sequence: overview.nextSequence,
    };
    async function shot(name, width) {
      await page.setViewportSize({ width, height: 900 });
      await page.evaluate(() => document.fonts.ready);
      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth > innerWidth,
      );
      assert.equal(overflow, false, name + " overflow " + width);
      const axe = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
        .analyze();
      assert.deepEqual(
        axe.violations.map((v) => ({ id: v.id, nodes: v.nodes.length })),
        [],
      );
      const screenshot = `${output}/${name}-${width}.png`;
      await page.screenshot({ path: screenshot, fullPage: true });
      report.screens.push({
        name,
        width,
        screenshot,
        overflow: false,
        axeViolations: 0,
      });
    }
    for (const width of [1440, 768, 390])
      await shot("real-discussion-unavailable", width);

    // Render fixture: no provider call, no fixture submitted to the live API/database.
    const issue = overview.issues.find((i) => i.title === title);
    const event = overview.events.find((e) => e.issueId === issue.id);
    const sourceId = "fixture:agreement:scope";
    const result = {
      analysis: {
        requirements: [
          {
            id: "R1",
            statement: "Add an offline CSV dashboard.",
            classification: "FUNCTIONAL",
            citations: [
              {
                sourceId: "fixture:request",
                start: 0,
                end: 29,
                quote: "Add an offline CSV dashboard.",
              },
            ],
            uncertainties: ["Budget and schedule require human estimates."],
          },
        ],
        relations: [],
        scope: {
          label: "OUT_OF_SCOPE",
          explanation:
            "VISUAL TEST FIXTURE — API-only signed scope excludes a dashboard. This text is not actual model reasoning.",
          agreementCitations: [
            { sourceId, start: 0, end: 9, quote: "API only." },
          ],
          affectedSourceIds: [sourceId],
        },
        questions: ["Who will estimate and review the new work?"],
      },
      grounding: {
        assessments: [
          {
            requirementId: "R1",
            status: "SUPPORTED",
            explanation: "Fixture quotation, not measured model performance.",
          },
        ],
      },
      impacts: [
        {
          sourceId: "fixture:contributor-2",
          level: "INDIRECT",
          path: [
            {
              source: sourceId,
              target: "fixture:task",
              kind: "CONTAINS",
              provenance: "STORED_PROJECT_LINK",
            },
            {
              source: "fixture:task",
              target: "fixture:contributor-2",
              kind: "ASSIGNED_TO",
              provenance: "STORED_PROJECT_LINK",
            },
          ],
        },
      ],
      acceptedObligations: [],
      humanReviewRequired: true,
      estimates: { cost: null, schedule: null, workload: null },
      evidenceAlignment: "NOT_ASSESSED_PRIVATE_BYTES_WITHHELD",
      when: {
        decision: "OFFER_OPTIONS",
        explanation:
          "VISUAL TEST FIXTURE — a grounded scope disagreement needs clarification.",
        sourceIds: [sourceId],
      },
      mediation: {
        message:
          "VISUAL TEST FIXTURE — consider keeping the signed scope or reviewing a separate prospective milestone.",
        options: [
          {
            id: "O1",
            title: "Keep current scope",
            description: "Preserve all existing commitments.",
          },
          {
            id: "O2",
            title: "Review new work",
            description:
              "Create a separately reviewed unfunded milestone; estimates remain unknown.",
          },
        ],
        questions: ["Which option should the parties discuss?"],
        proposal: {
          type: "AMENDMENT",
          baseVersion: "1",
          changes: {},
          rationale:
            "VISUAL TEST FIXTURE — review prospective work; do not rewrite funded terms.",
        },
      },
    };
    const fixture = structuredClone(overview);
    fixture.analyses = [
      {
        id: "00000000-0000-4000-8000-000000000001",
        issueId: issue.id,
        status: "SUCCEEDED",
        contextHash: "a".repeat(64),
        baseVersion: "1",
        sequence: overview.nextSequence,
        model: "VISUAL_TEST_FIXTURE_NOT_AN_LLM",
        promptVersion: "fixture-only",
        result,
        errorCode: null,
        trace: { requests: 0 },
        createdAt: event.observedAt,
      },
    ];
    fixture.providerConfigured = false;
    await page.route(
      "**/api/v1/projects/7ef0a3c1-6cb9-4920-b920-f957b51b782f/intelligence",
      (route) =>
        route.fulfill({
          status: 200,
          contentType: "application/json",
          body: JSON.stringify(fixture),
        }),
    );
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.reload();
    await page
      .locator(".project-picker select")
      .selectOption("7ef0a3c1-6cb9-4920-b920-f957b51b782f");
    await page
      .locator("nav")
      .getByRole("button", { name: "Agreement intelligence", exact: true })
      .click();
    await page
      .getByLabel("Negotiation issue")
      .selectOption(issue.id);
    await page
      .getByText("VISUAL_TEST_FIXTURE_NOT_AN_LLM", { exact: false })
      .first()
      .waitFor();
    assert.equal(
      await page
        .getByText("explicit decisions unresolved", { exact: false })
        .first()
        .textContent(),
      "5 explicit decisions unresolved. Preferences and approvals here are advisory.",
    );
    await page
      .getByRole("button", {
        name: "Review an agreement-change proposal",
        exact: true,
      })
      .click();
    for (const width of [1440, 768, 390])
      await shot("fixture-intelligence-review", width);
    report.renderFixtures = {
      onlyBrowserInterception: true,
      realProviderCalls: 0,
      fixtureMutations: 0,
    };
    assert.deepEqual(report.pageErrors, []);
    fs.writeFileSync(
      "docs/testing/phase4-browser.json",
      JSON.stringify(report, null, 2) + "\n",
    );
    console.log(JSON.stringify(report));
  } catch (error) {
    await page.screenshot({
      path: output + "/browser-failure.png",
      fullPage: true,
    });
    fs.writeFileSync(
      "docs/testing/phase4-browser-failure.txt",
      (await page.locator("main").innerText()).slice(0, 5000),
    );
    throw error;
  } finally {
    if (session)
      await context.request.post(origin + "/api/v1/auth/logout", {
        headers: { Origin: origin, "X-CSRF-Token": session.csrfToken },
      });
    await browser.close();
  }
})().catch((e) => {
  console.error("PHASE4_BROWSER_FAILED", e.message);
  process.exitCode = 1;
});
