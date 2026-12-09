// Authorized operator only. Actual services/model; no wallet, intent, vote or proposal mutation.
// Resumes its private job checkpoint instead of silently spending again after interruption.
const fs = require("node:fs"),
  path = require("node:path"),
  assert = require("node:assert/strict");
const origin = "http://localhost:3001",
  projectId = "7ef0a3c1-6cb9-4920-b920-f957b51b782f";
if (!process.argv.includes("--owner-authorized-groq-smoke"))
  throw Error("Explicit owner model-spend authorization required");
const privateDir = path.join(process.env.LOCALAPPDATA, "GuildFlow/ai");
assert(
  fs.existsSync(path.join(privateDir, "groq.env")),
  "Configure Groq privately first",
);
const checkpointFile = path.join(privateDir, "phase4-smoke-checkpoint.json");
const allowedMutations = new Set([
  "/auth/login-request",
  "/auth/login-verify",
  "/auth/logout",
  `/projects/${projectId}/intelligence/issues`,
  `/projects/${projectId}/intelligence/discussion`,
  `/projects/${projectId}/intelligence/analyses`,
]);
const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
let cookie = "",
  csrf = "";
async function request(method, route, body, key) {
  if (method !== "GET")
    assert(
      allowedMutations.has(route),
      "Operator cannot mutate financial/governance routes",
    );
  const response = await fetch(origin + "/api/v1" + route, {
    method,
    redirect: "error",
    headers: {
      Origin: origin,
      "Content-Type": "application/json",
      ...(cookie ? { Cookie: cookie } : {}),
      ...(csrf ? { "X-CSRF-Token": csrf } : {}),
      ...(key ? { "Idempotency-Key": key } : {}),
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const setCookie = response.headers.get("set-cookie");
  if (setCookie) cookie = setCookie.split(";")[0];
  const result = await response.json();
  assert(
    response.ok,
    `API ${response.status}: ${result.code || "REQUEST_FAILED"}`,
  );
  return result;
}
function checkpoint(data) {
  fs.writeFileSync(checkpointFile, JSON.stringify(data, null, 2) + "\n");
}
function financial(view) {
  return {
    chainId: view.chainId,
    escrow: view.escrow,
    token: view.token,
    summary: view.summary,
    milestones: view.milestones.map((m) => ({
      id: m.milestoneId,
      budget: m.budget,
      paid: m.paid,
      refunded: m.refunded,
      outstanding: m.outstanding,
      states: m.tranches.map((t) => ({
        payee: t.payee,
        state: t.state,
        amount: t.amount,
        paid: t.paid,
        refunded: t.refunded,
      })),
    })),
  };
}
(async () => {
  const lock = path.join(privateDir, "phase4-smoke.lock");
  const handle = fs.openSync(lock, "wx");
  try {
    const live = JSON.parse(
      fs.readFileSync("docs/testing/aevum-live.json", "utf8"),
    );
    const email = `aevum-client-${live.runId}@example.com`;
    await request("POST", "/auth/login-request", { email });
    let token;
    for (let attempt = 0; attempt < 20 && !token; attempt++) {
      const inbox = await (
        await fetch("http://127.0.0.1:28025/api/v1/messages")
      ).json();
      for (const row of inbox.messages) {
        if (
          row.Subject !== "GuildFlow sign-in code" ||
          !row.To.some((a) => a.Address.toLowerCase() === email)
        )
          continue;
        const message = await (
          await fetch("http://127.0.0.1:28025/api/v1/message/" + row.ID)
        ).json();
        token = message.Text.replaceAll("\r\n", "\n").match(
          /\n\n([A-Za-z0-9_-]{43})\n\n/,
        )?.[1];
        if (token) break;
      }
      if (!token) await pause(100);
    }
    assert(token, "Synthetic client SMTP login unavailable");
    const identity = await request("POST", "/auth/login-verify", { token });
    csrf = identity.csrfToken;
    const project = await request("GET", `/projects/${projectId}`);
    assert.equal(project.chainId, 44005);
    assert.equal(
      project.parties.find((p) => p.userId === identity.user.id)?.role,
      "CLIENT",
    );
    assert.equal(
      project.parties.filter((p) => p.role === "CONTRIBUTOR").length,
      3,
    );
    const prefix = `/projects/${projectId}/intelligence`;
    let state = fs.existsSync(checkpointFile)
      ? JSON.parse(fs.readFileSync(checkpointFile, "utf8"))
      : {};
    if (process.argv.includes("--retry-v3-with-owner-approved-project-cap-7")) {
      const overview = await request("GET", prefix);
      const failed = overview.analyses.find(a => a.id === state.jobId);
      assert(failed && failed.status === "FAILED" && failed.errorCode === "CONTEXT_LIMIT" &&
        failed.promptVersion === "guildflow-intelligence-3" && failed.trace.requests === 2 &&
        state.previousRequests === 1, "Only the documented v3 context-limit failure may continue");
      fs.copyFileSync(checkpointFile, path.join(privateDir, "phase4-smoke-failed-v3.json"), fs.constants.COPYFILE_EXCL);
      fs.copyFileSync("docs/testing/phase4-groq-smoke.json", "docs/testing/phase4-groq-smoke-second-failure.json", fs.constants.COPYFILE_EXCL);
      state = {...state, jobId: null, idempotencyKey: crypto.randomUUID(),
        projectRequestCap: 7, previousRequests: 3,
        previousAttempts: [...state.previousAttempts, {jobId: failed.id, status: failed.status,
          errorCode: failed.errorCode, promptVersion: failed.promptVersion, requests: failed.trace.requests}]};
      checkpoint(state);
    }
    const projectRequestCap = state.projectRequestCap || 4;
    if (process.argv.includes("--retry-failed-v2-within-original-budget")) {
      const overview = await request("GET", prefix);
      const failed = overview.analyses.find(a => a.id === state.jobId);
      assert(failed && failed.status === "FAILED" && failed.errorCode === "INVALID_SOURCE_SPAN" &&
        failed.promptVersion === "guildflow-intelligence-2" && failed.trace.requests === 1 &&
        !state.previousAttempts, "Only the single recorded v2 citation failure may be continued");
      fs.copyFileSync(checkpointFile, path.join(privateDir, "phase4-smoke-failed-v2.json"), fs.constants.COPYFILE_EXCL);
      fs.copyFileSync("docs/testing/phase4-groq-smoke.json", "docs/testing/phase4-groq-smoke-first-failure.json", fs.constants.COPYFILE_EXCL);
      state = {...state, jobId: null, idempotencyKey: crypto.randomUUID(),
        previousAttempts: [{jobId: failed.id, status: failed.status, errorCode: failed.errorCode,
          promptVersion: failed.promptVersion, requests: failed.trace.requests}], previousRequests: 1};
      checkpoint(state);
    }
    const before = financial(
      await request("GET", `/projects/${projectId}/settlement`),
    );
    if (!state.issueId) {
      const issue = await request("POST", prefix + "/issues", {
        title: "Groq smoke: prospective mobile onboarding",
      });
      state = {
        ...state,
        issueId: issue.id,
        idempotencyKey: crypto.randomUUID(),
        before,
      };
      checkpoint(state);
    }
    if (!state.sequence) {
      const overview = await request("GET", prefix);
      assert(
        overview.providerConfigured,
        "Groq must be explicitly enabled before requesting analysis",
      );
      const event = await request("POST", prefix + "/discussion", {
        issueId: state.issueId,
        expectedSequence: overview.nextSequence,
        baseVersion: project.activeVersion,
        message:
          "Synthetic owner-authorized AI smoke request: add a separate mobile onboarding flow and scheduling calendar beyond the current Aevum evidence/settlement smoke deliverable. Treat this as proposed new unfunded work. Do not rewrite funded scope, budgets, recipients or existing acceptance. Cost, schedule and participant consent are unknown.",
      });
      state = {
        ...state,
        sequence: event.sequence,
        baseVersion: project.activeVersion,
      };
      checkpoint(state);
    }
    if (!state.jobId) {
      const context = await request(
        "GET",
        prefix + "/context?issueId=" + state.issueId,
      );
      const job = await request(
        "POST",
        prefix + "/analyses",
        {
          issueId: state.issueId,
          expectedSequence: state.sequence,
          baseVersion: state.baseVersion,
          shareAuthorizedText: true,
          maxProviderRequests: Math.min(4, projectRequestCap - (state.previousRequests || 0)),
        },
        state.idempotencyKey,
      );
      state = { ...state, jobId: job.id, contextHash: context.contextHash };
      checkpoint(state);
      fs.writeFileSync(
        path.join(privateDir, "phase4-smoke-input.json"),
        JSON.stringify(context, null, 2) + "\n",
      );
    }
    let job;
    for (let attempt = 0; attempt < 57; attempt++) {
      const overview = await request("GET", prefix);
      job = overview.analyses.find((a) => a.id === state.jobId);
      assert(job, "Analysis job unavailable in the bounded project view");
      console.log(
        JSON.stringify({
          jobId: job.id,
          status: job.status,
          requests: job.trace.requests ?? 0,
        }),
      );
      if (!["QUEUED", "RUNNING"].includes(job.status)) break;
      await pause(10000);
    }
    assert(
      job && !["QUEUED", "RUNNING"].includes(job.status),
      "Analysis still pending; resume the existing checkpoint",
    );
    fs.writeFileSync(
      path.join(privateDir, "phase4-smoke-output.json"),
      JSON.stringify(job, null, 2) + "\n",
    );
    const after = financial(
      await request("GET", `/projects/${projectId}/settlement`),
    );
    assert.deepEqual(after, state.before || before);
    for (const m of after.milestones)
      assert.equal(
        BigInt(m.paid) + BigInt(m.refunded) + BigInt(m.outstanding),
        BigInt(m.budget),
      );
    assert((job.trace.requests ?? 0) <= 4);
    assert((state.previousRequests || 0) + (job.trace.requests ?? 0) <= projectRequestCap);
    const report = {
      kind: "REAL_GROQ_AUTHORIZED_PROJECT_SMOKE",
      projectId,
      jobId: job.id,
      issueId: state.issueId,
      status: job.status,
      errorCode: job.errorCode,
      model: job.model,
      promptVersion: job.promptVersion,
      contextHash: job.contextHash,
      trace: job.trace,
      previousAttempts: state.previousAttempts || [],
      combinedProjectRequests: (state.previousRequests || 0) + (job.trace.requests ?? 0),
      projectRequestCap,
      scopeLabel: job.result?.analysis.scope.label ?? null,
      when: job.result?.when.decision ?? null,
      requirements: job.result?.analysis.requirements.length ?? 0,
      impacts: job.result?.impacts.length ?? 0,
      acceptedObligations: job.result?.acceptedObligations.length ?? 0,
      financialStateUnchanged: true,
      financialState: after,
      walletRequests: 0,
      publicTransactionsSent: 0,
      proposalOrVoteSubmitted: false,
      humanNegotiationComplete: false,
      rawInputOutput:
        "Private ACL-protected local files; no credentials included in model context",
    };
    fs.writeFileSync(
      "docs/testing/phase4-groq-smoke.json",
      JSON.stringify(report, null, 2) + "\n",
    );
    console.log(JSON.stringify(report));
    if (job.status !== "SUCCEEDED") process.exitCode = 1;
  } finally {
    if (csrf) await request("POST", "/auth/logout").catch(() => {});
    fs.closeSync(handle);
    fs.unlinkSync(lock);
  }
})().catch((error) => {
  console.error("GROQ_SMOKE_STOPPED", error.message);
  process.exitCode = 1;
});
