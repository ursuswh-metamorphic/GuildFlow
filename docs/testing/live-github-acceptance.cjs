// Local synthetic acceptance only. No signing, raw snapshot export or credential logs.
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
const stage = process.env.GUILDFLOW_BUILD;
assert(stage, "Set GUILDFLOW_BUILD to the locked NTFS development copy");
const { request } = require(path.join(stage, "node_modules/playwright"));
const { keccak256, stringToHex, createPublicClient, http } = require(path.join(stage, "node_modules/viem"));
const canonicalizeModule = require(path.join(stage, "node_modules/canonicalize"));
const canonicalize = canonicalizeModule.default ?? canonicalizeModule;
const run = JSON.parse(fs.readFileSync("docs/testing/aevum-live.json", "utf8"));
const output = "docs/testing/live-github-acceptance.json";
const mode = process.argv[2];
assert(["prepare", "collect", "confirm-anchor", "disconnect"].includes(mode), "Choose prepare, collect, confirm-anchor or disconnect");
let phase = "local authentication";

(async () => {
  const context = await request.newContext({ baseURL: "http://localhost:8000", timeout: 90000 });
  const origin = { Origin: "http://localhost:3000" };
  let session;
  try {
    const email = `aevum-contributor-1-lead-${run.runId}@example.com`;
    assert((await context.post("/api/v1/auth/login-request", { headers: origin, data: { email } })).ok());
    const inbox = await (await fetch("http://127.0.0.1:18025/api/v1/messages")).json();
    let token;
    for (const message of inbox.messages) {
      if (message.Subject !== "GuildFlow sign-in code" || !message.To.some(a => a.Address.toLowerCase() === email)) continue;
      const detail = await (await fetch("http://127.0.0.1:18025/api/v1/message/" + message.ID)).json();
      token = detail.Text.replaceAll("\r\n", "\n").match(/\n\n([A-Za-z0-9_-]{43})\n\n/)?.[1];
      if (token) break;
    }
    assert(token, "Local SMTP code unavailable");
    const verified = await context.post("/api/v1/auth/login-verify", { headers: origin, data: { token } });
    assert(verified.ok(), "Synthetic login failed");
    session = await verified.json();
    async function api(method, endpoint, data) {
      const response = await context.fetch("/api/v1" + endpoint, {
        method, data, headers: { ...origin, "X-CSRF-Token": session.csrfToken },
      });
      if (!response.ok()) console.error(`HTTP_${response.status()} ${method} ${endpoint}`);
      assert(response.ok(), `${method} ${endpoint}: HTTP ${response.status()}`);
      return response.json();
    }
    const base = `/projects/${run.projectId}`;
    const report = fs.existsSync(output) ? JSON.parse(fs.readFileSync(output, "utf8")) : {
      kind: "LIVE_GITHUB_ACCEPTANCE_CHECKPOINT", projectId: run.projectId,
      repositoryId: 1476520714, installationId: 187102220, pullNumber: 1,
      transactionsSent: 0, terminalHistoryModified: false,
    };
    assert.equal(report.projectId, run.projectId);
    const milestoneId = keccak256(stringToHex("GuildFlow live GitHub prospective evidence milestone v1"));
    if (mode === "prepare") {
      const milestones = (await api("GET", base + "/milestones?limit=100")).items;
      if (!milestones.some(row => row.milestone.milestoneId === milestoneId)) {
        await api("POST", base + "/milestones", { expectedRevision: 0, milestone: {
          milestoneId, title: "Synthetic GitHub provenance walkthrough",
          scope: "Dedicated private repository PR collection; unsigned prospective draft only.",
          acceptanceCriteria: "Exact repository, numeric author and canonical snapshot independently verified. No quality or payment acceptance implied.",
          token: run.token.toLowerCase(), budget: "1000000",
          submissionDeadline: String(Math.floor(Date.now() / 1000) + 7 * 86400),
          reviewSeconds: "3600", challengeSeconds: "3600", resolutionSeconds: "3600",
          allocations: [{ payee: run.wallets["contributor-1-lead"].toLowerCase(), amount: "1000000", fallbackPayeeBps: "5000" }],
        }});
      }
      const tasks = (await api("GET", base + "/tasks?limit=100")).items;
      let task = tasks.find(row => row.milestoneId === milestoneId && row.assigneeId === session.user.id);
      if (!task) task = await api("POST", base + "/tasks", {
        milestoneId, assigneeId: session.user.id,
        title: "Collect and independently verify synthetic pull request #1",
        acceptanceCriteria: "Match GitHub author 171326675 and repository 1476520714; preserve source bytes and verify scoped Merkle inclusion. No financial acceptance.",
      });
      report.milestoneId = milestoneId;
      report.taskId = task.id;
      report.prospectiveDraftOnly = true;
    } else if (mode === "confirm-anchor") {
      phase = "public anchor receipt lookup";
      const journal = JSON.parse(fs.readFileSync("docs/testing/github-aevum-anchor.json", "utf8"));
      const entry = journal.transactions.GITHUB_SOURCE_ANCHOR;
      assert.equal(journal.scope.batchId, report.batchId);
      assert.equal(entry.status, "CONFIRMED");
      const confirmed = await api("POST", `/evidence/batches/${report.batchId}/confirm`, { txHash: entry.txHash });
      assert.equal(confirmed.status, "CONFIRMED");
      const bundle = await api("GET", `/evidence/${report.evidenceId}/proof?batchId=${report.batchId}`);
      const deployment = JSON.parse(fs.readFileSync("deployments/aevum/evidence.json", "utf8"));
      const { verifyAnchor } = await import(pathToFileURL(path.join(stage, "scripts/verify-evidence.mjs")).href);
      phase = "independent canonical receipt and on-chain commitment verification";
      const verification = await verifyAnchor(bundle,
        createPublicClient({ transport: http("https://rpc-test.qday.info", { timeout: 20000, retryCount: 1 }) }),
        { registry: deployment.address, registryCodeHash: deployment.codeHash, chainId: 44005, confirmations: 2 });
      fs.writeFileSync("docs/testing/github-anchor-independent.json", JSON.stringify(verification, null, 2) + "\n");
      report.anchorConfirmed = true;
      report.anchorTxHash = entry.txHash;
      report.anchorExplorer = entry.explorer;
      report.anchorActualFeeUnits = String(BigInt(entry.receipt.gasUsed) * BigInt(entry.receipt.effectiveGasPrice));
      report.publicAnchorTransactionsObserved = 1;
      phase = "unchanged protected settlement conservation";
      const settlement = await api("GET", base + "/settlement");
      assert.deepEqual(settlement.summary, { budget: "2000000", outstanding: "0", paid: "1600000", refunded: "400000" });
      report.protectedSettlementConservation = settlement.summary;
    } else if (mode === "disconnect") {
      assert(report.anchorConfirmed && report.integrationId, "Verify anchor before testing revocation");
      phase = "project grant revocation";
      await api("DELETE", base + "/integrations/github/" + report.integrationId);
      const connections = (await api("GET", base + "/integrations/github")).items;
      assert(connections.some(row => row.id === report.integrationId && row.active === false));
      const response = await context.post("/api/v1" + base + "/evidence/import", {
        headers: { ...origin, "X-CSRF-Token": session.csrfToken },
        data: { integrationId: report.integrationId, pullNumber: 1, taskId: report.taskId },
      });
      assert.equal(response.status(), 409);
      const rejected = await response.json();
      assert.equal(rejected.code, "GITHUB_DISCONNECTED");
      const preserved = await api("GET", `/evidence/${report.evidenceId}/proof?batchId=${report.batchId}`);
      assert.equal(preserved.root, report.root);
      assert.equal(preserved.status, "CONFIRMED");
      report.projectGrantRevoked = true;
      report.revokedImportHTTPStatus = 409;
      report.anchoredEvidencePreservedAfterRevocation = true;
      report.githubAppInstallationRevoked = false;
    } else {
      assert(report.taskId, "Run prepare first");
      phase = "repository grant lookup";
      const integrations = (await api("GET", base + "/integrations/github")).items;
      const integration = integrations.find(row => row.active && row.repositoryId === report.repositoryId && row.installationId === report.installationId);
      assert(integration, "OWNER_PROJECT_REPOSITORY_OAUTH_REQUIRED");
      const input = { integrationId: integration.id, pullNumber: 1, taskId: report.taskId,
        summary: "Actual authenticated synthetic PR readback; source authenticity is separate from quality and acceptance." };
      phase = "actual PR collection";
      const evidence = await api("POST", base + "/evidence/import", input);
      phase = "numeric source identity and canonical record verification";
      assert.equal(evidence.record.verificationLevel, "SOURCE_VERIFIED");
      phase = "numeric author verification";
      assert.equal(evidence.record.sourceActorId, "171326675");
      phase = "numeric repository verification";
      assert.equal(evidence.source.repositoryId, String(report.repositoryId));
      phase = "canonical bytes verification";
      assert.equal(evidence.canonicalRecord, canonicalize(evidence.record));
      phase = "canonical hash verification";
      assert.equal(evidence.recordHash, keccak256(stringToHex(evidence.canonicalRecord)));
      phase = "private snapshot hash verification";
      const snapshot = await context.get("/api/v1/evidence/" + evidence.id + "/snapshot");
      assert(snapshot.ok());
      assert.equal(keccak256(await snapshot.body()), evidence.contentHash);
      phase = "duplicate import verification";
      const duplicate = await api("POST", base + "/evidence/import", input);
      assert.equal(duplicate.id, evidence.id);
      phase = "batch construction and independent Merkle verification";
      const batch = await api("POST", base + "/evidence/batches", { recordIds: [evidence.id] });
      const { verifyIntegrity } = await import(pathToFileURL(path.join(stage, "scripts/verify-evidence.mjs")).href);
      assert(verifyIntegrity(batch).integrityValid);
      report.evidenceId = evidence.id;
      report.batchId = batch.id;
      report.root = batch.root;
      report.snapshotHashVerified = true;
      report.independentMerkleProofVerified = true;
      report.importDeduplicated = true;
      report.sourceVerified = true;
      report.numericGitHubAuthorId = Number(evidence.record.sourceActorId);
      report.contributorOAuthMappingVerified = true;
      report.anchorConfirmed = batch.status === "CONFIRMED";
      report.integrationId = integration.id;
      // Canonical source prose/raw snapshot remain private; only public commitment metadata saved.
    }
    report.checkedAt = new Date().toISOString();
    fs.writeFileSync(output, JSON.stringify(report, null, 2) + "\n");
    console.log(JSON.stringify(report));
  } finally {
    if (session) await context.post("/api/v1/auth/logout", { headers: { ...origin, "X-CSRF-Token": session.csrfToken } });
    await context.dispose();
  }
})().catch(() => {
  // Playwright timeout messages contain request headers; never print the exception.
  console.error("LIVE_GITHUB_CHECK_STOPPED at " + phase + "; exception headers suppressed; no broadcast occurred.");
  process.exitCode = 1;
});
