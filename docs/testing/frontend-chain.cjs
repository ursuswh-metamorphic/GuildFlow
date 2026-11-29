// Isolated synthetic team against the running local API, Mailpit and Anvil. Refuses other chains.
const fs = require("node:fs"),
  path = require("node:path"),
  assert = require("node:assert/strict");
const { chromium } = require(process.env.GUILDFLOW_PLAYWRIGHT || "playwright");
const stage = process.env.GUILDFLOW_BUILD;
const {
  createPublicClient,
  createWalletClient,
  http,
  encodeFunctionData,
} = require(path.join(stage, "node_modules/viem"));
const { privateKeyToAccount, generatePrivateKey } = require(
  path.join(stage, "node_modules/viem/accounts"),
);
const rpc = createPublicClient({ transport: http("http://127.0.0.1:8545") });
const base = "http://localhost:3000/api/v1";
const report = {
  chainId: 31337,
  synthetic: true,
  transactions: [],
  screens: [],
};
const out = path.resolve("docs/design/production");
(async () => {
  assert.equal(await rpc.getChainId(), 31337);
  const browser = await chromium.launch({ channel: "chrome" });
  const people = [];
  async function mail(email) {
    const inbox = await (
      await fetch("http://localhost:18025/api/v1/messages")
    ).json();
    for (const m of inbox.messages) {
      const b = await (
        await fetch("http://localhost:18025/api/v1/message/" + m.ID)
      ).json();
      if (JSON.stringify(b.To).includes(email))
        return (
          b.Text.match(/token=([^\s]+)/)?.[1] ||
          b.Text.match(/[A-Za-z0-9_-]{40,}/)?.[0]
        );
    }
    throw Error("Mail absent");
  }
  async function person(i) {
    const context = await browser.newContext(),
      wallet = privateKeyToAccount(generatePrivateKey()),
      page = await context.newPage();
    const email = "chain-ui-" + Date.now() + "-" + i + "@example.com";
    let csrf = "";
    const request = async (
      url,
      body,
      method = body === undefined ? "GET" : "POST",
    ) => {
      const r = await context.request.fetch(base + url, {
        method,
        headers: {
          Origin: "http://localhost:3000",
          "X-CSRF-Token": csrf,
          "Idempotency-Key": crypto.randomUUID(),
        },
        ...(body === undefined ? {} : { data: body }),
      });
      const v = await r.json();
      assert(r.ok(), url + " " + JSON.stringify(v));
      return v;
    };
    await request("/auth/login-request", { email });
    const id = await request("/auth/login-verify", {
      token: decodeURIComponent(await mail(email)),
    });
    csrf = id.csrfToken;
    const addr = wallet.address.toLowerCase();
    const c = await request("/wallets/challenge", {
      address: addr,
      chainId: 31337,
    });
    await request("/wallets/verify", {
      challengeId: c.id,
      message: c.message,
      signature: await wallet.signMessage({ message: c.message }),
    });
    await rpc.request({
      method: "anvil_setBalance",
      params: [addr, "0x56bc75e2d63100000"],
    });
    const sender = createWalletClient({
      account: wallet,
      transport: http("http://127.0.0.1:8545"),
    });
    await page.exposeFunction("walletRPC", async ({ method, params }) => {
      if (method === "eth_requestAccounts") return [wallet.address];
      if (method === "eth_chainId") return "0x7a69";
      if (method === "eth_signTypedData_v4")
        return wallet.signTypedData(JSON.parse(params[1]));
      if (method === "eth_sendTransaction") {
        const tx = params[0];
        return sender.sendTransaction({
          chain: null,
          to: tx.to,
          data: tx.data,
          value: BigInt(tx.value),
        });
      }
      if (["eth_getBalance", "eth_gasPrice", "eth_call"].includes(method))
        return rpc.request({ method, params });
      throw Error("Unsupported test wallet call " + method);
    });
    await page.addInitScript(() => {
      window.ethereum = { request: (args) => window.walletRPC(args) };
    });
    const p = { context, page, wallet, addr, id, request, email };
    people.push(p);
    return p;
  }
  const pause = (ms) => new Promise((r) => setTimeout(r, ms));
  async function receipt(hash, action) {
    await rpc.waitForTransactionReceipt({ hash });
    await pause(2500);
    report.transactions.push({ action, txHash: hash });
  }
  async function select(p, section, projectId) {
    await p.page.goto("http://localhost:3000");
    await p.page.locator(".project-picker select").selectOption(projectId);
    await p.page.locator(".role-line").waitFor();
    await p.page
      .locator("nav")
      .getByRole("button", { name: section, exact: true })
      .click();
  }
  async function confirmUI(p) {
    await p.page
      .getByRole("button", { name: "Approve in wallet", exact: true })
      .click();
    await p.page
      .getByRole("button", { name: "Check canonical receipt" })
      .waitFor();
    await pause(3500);
    for (let i = 0; i < 5; i++) {
      await p.page
        .getByRole("button", { name: "Check canonical receipt" })
        .click();
      await pause(700);
      if (
        await p.page
          .locator("dialog")
          .getByRole("status")
          .textContent()
          .then((t) => /confirmed/i.test(t))
      )
        return;
    }
    throw Error("UI confirmation stayed pending");
  }
  try {
    const lead = await person(0),
      second = await person(1),
      client = await person(2),
      resolver = await person(3);
    const guild = await lead.request("/guilds", {
      name: "Synthetic UI Chain Studio",
    });
    let project = await lead.request("/guilds/" + guild.id + "/projects", {
      name: "Synthetic UI Field Atlas",
      chainId: 31337,
      leadWalletAddress: lead.addr,
    });
    for (const [p, role] of [
      [second, "CONTRIBUTOR"],
      [client, "CLIENT"],
      [resolver, "RESOLVER"],
    ]) {
      await lead.request("/guilds/" + guild.id + "/invites", {
        email: p.email,
        role,
        projectId: project.id,
      });
      await p.request("/invites/accept", {
        token: decodeURIComponent(await mail(p.email)),
        walletAddress: p.addr,
      });
    }
    project = await lead.request("/projects/" + project.id);
    const latest = await rpc.getBlock();
    const now = Number(latest.timestamp);
    const mid = "0x" + crypto.randomUUID().replaceAll("-", "").padEnd(64, "0");
    const m = {
      milestoneId: mid,
      title: "Synthetic field guide",
      scope: "Local UI chain validation",
      acceptanceCriteria: "Recorded text delivery",
      token: project.token,
      budget: "2000000",
      submissionDeadline: String(now + 7200),
      reviewSeconds: "120",
      challengeSeconds: "60",
      resolutionSeconds: "180",
      allocations: [lead, second]
        .map((p) => ({
          payee: p.addr,
          amount: "1000000",
          fallbackPayeeBps: "5000",
        }))
        .sort((a, b) => a.payee.localeCompare(b.payee)),
    };
    await lead.request("/projects/" + project.id + "/milestones", {
      milestone: m,
    });
    const manifest = {
      schemaVersion: "1",
      chainId: "31337",
      registry: project.registry,
      escrow: project.escrow,
      projectId: project.chainProjectId,
      version: "1",
      prevHash: "0x" + "0".repeat(64),
      client: client.addr,
      contributors: [lead.addr, second.addr].sort(),
      resolver: resolver.addr,
      title: project.name,
      scope: "Synthetic UI chain validation",
      acceptanceCriteria: "Recorded text delivery",
      signDeadline: String(now + 3600),
      milestones: [m],
    };
    const candidate = await lead.request(
      "/projects/" + project.id + "/agreements/freeze",
      { baseVersion: "0", manifest },
    );
    for (const p of [second, client, resolver])
      await p.request("/agreements/" + candidate.id + "/signatures", {
        signer: p.addr,
        signature: await p.wallet.signTypedData(candidate.typedData),
      });
    await select(lead, "Agreement center", project.id);
    await lead.page
      .getByLabel(
        "I reviewed this exact version, recipients, amounts, dates and fallback.",
      )
      .check();
    await lead.page
      .getByRole("button", { name: "Sign reviewed agreement" })
      .click();
    await lead.page.waitForTimeout(700);
    await lead.page.getByRole("button", { name: "Prepare activation" }).click();
    await confirmUI(lead);
    await lead.page.getByRole("button", { name: "Close ×" }).click();
    const activated = await lead.request(
      "/projects/" + project.id + "/agreements",
    );
    assert.equal(activated.items[0].status, "ACTIVE");
    report.agreementActivation = true;
    async function intent(p, input) {
      const v = await p.request(
        "/projects/" + project.id + "/tx-intents",
        input,
      );
      const w = createWalletClient({
        account: p.wallet,
        transport: http("http://127.0.0.1:8545"),
      });
      const hash = await w.sendTransaction({
        chain: null,
        to: v.transaction.to,
        data: v.transaction.data,
        value: 0n,
      });
      await receipt(hash, input.action);
      const c = await p.request("/tx-intents/" + v.id + "/broadcast", {
        txHash: hash,
      });
      assert.equal(c.status, "CONFIRMED");
      return hash;
    }
    const [funder] = await rpc.request({ method: "eth_accounts" });
    const tokenHash = await rpc.request({
      method: "eth_sendTransaction",
      params: [
        {
          from: funder,
          to: project.token,
          data: encodeFunctionData({
            abi: [
              {
                type: "function",
                name: "transfer",
                stateMutability: "nonpayable",
                inputs: [
                  { name: "to", type: "address" },
                  { name: "amount", type: "uint256" },
                ],
                outputs: [{ type: "bool" }],
              },
            ],
            functionName: "transfer",
            args: [client.addr, 2000000n],
          }),
        },
      ],
    });
    await receipt(tokenHash, "SEED_LOCAL_MOCK_TOKEN");
    await intent(client, { action: "APPROVE_TOKEN", milestoneId: mid });
    await intent(client, { action: "FUND", milestoneId: mid });
    const task = await lead.request("/projects/" + project.id + "/tasks", {
      milestoneId: mid,
      assigneeId: lead.id.user.id,
      title: "Synthetic guide delivery",
      acceptanceCriteria: "Recorded text delivery",
    });
    // Private text upload uses the actual multipart endpoint.
    const upload = await lead.context.request.post(
      base + "/projects/" + project.id + "/evidence/upload",
      {
        headers: {
          Origin: "http://localhost:3000",
          "X-CSRF-Token": (await lead.request("/me")).csrfToken,
          "Idempotency-Key": crypto.randomUUID(),
        },
        multipart: {
          taskId: task.id,
          summary: "Synthetic UI evidence",
          file: {
            name: "delivery.txt",
            mimeType: "text/plain",
            buffer: Buffer.from("Synthetic field guide delivery"),
          },
        },
      },
    );
    assert(upload.ok(), await upload.text());
    const e = await upload.json();
    const batch = await lead.request(
      "/projects/" + project.id + "/evidence/batches",
      { recordIds: [e.id] },
    );
    const anchor = await intent(lead, { action: "ANCHOR", batchId: batch.id });
    await lead.request("/evidence/batches/" + batch.id + "/confirm", {
      txHash: anchor,
    });
    await intent(lead, {
      action: "SUBMIT",
      milestoneId: mid,
      root: batch.root,
    });
    await select(lead, "Evidence center", project.id);
    await lead.page
      .getByRole("button", { name: /Synthetic UI evidence/ })
      .click();
    await lead.page
      .getByRole("button", { name: "Inspect batch proofs" })
      .click();
    await lead.page
      .getByRole("button", { name: "Verify inclusion and anchor" })
      .click();
    await lead.page
      .getByText("Integrity true · anchor confirmed true")
      .waitFor();
    report.evidenceProof = true;
    await select(client, "Client acceptance", project.id);
    await client.page
      .getByRole("button", { name: "Review acceptance", exact: true })
      .click();
    await confirmUI(client);
    await client.page.screenshot({
      path: path.join(out, "client-confirmed-chain.png"),
      fullPage: true,
    });
    report.screens.push("client-confirmed-chain.png");
    await pause(65000);
    await intent(lead, { action: "CLAIM", milestoneId: mid, payee: lead.addr });
    const secondTask = await lead.request(
      "/projects/" + project.id + "/tasks",
      {
        milestoneId: mid,
        assigneeId: second.id.user.id,
        title: "Synthetic legend delivery",
        acceptanceCriteria: "Recorded text delivery",
      },
    );
    const secondUpload = await second.context.request.post(
      base + "/projects/" + project.id + "/evidence/upload",
      {
        headers: {
          Origin: "http://localhost:3000",
          "X-CSRF-Token": (await second.request("/me")).csrfToken,
          "Idempotency-Key": crypto.randomUUID(),
        },
        multipart: {
          taskId: secondTask.id,
          summary: "Synthetic legend evidence",
          file: {
            name: "legend.txt",
            mimeType: "text/plain",
            buffer: Buffer.from("Synthetic legend delivery"),
          },
        },
      },
    );
    assert(secondUpload.ok(), await secondUpload.text());
    const secondEvidence = await secondUpload.json();
    const secondBatch = await second.request(
      "/projects/" + project.id + "/evidence/batches",
      { recordIds: [secondEvidence.id] },
    );
    const secondAnchor = await intent(second, {
      action: "ANCHOR",
      batchId: secondBatch.id,
    });
    await second.request("/evidence/batches/" + secondBatch.id + "/confirm", {
      txHash: secondAnchor,
    });
    await intent(second, {
      action: "SUBMIT",
      milestoneId: mid,
      root: secondBatch.root,
    });
    const reason = await second.request(
      "/projects/" + project.id + "/disputes/draft",
      {
        milestoneId: mid,
        payee: second.addr,
        rationale: "Synthetic bounded case",
      },
    );
    await intent(second, {
      action: "DISPUTE",
      milestoneId: mid,
      payee: second.addr,
      reasonHash: reason.hash,
    });
    const decision = await resolver.request(
      "/projects/" + project.id + "/disputes/decision-draft",
      {
        milestoneId: mid,
        payee: second.addr,
        rationale: "Synthetic reviewed split",
        awardPayeeUnits: "600000",
      },
    );
    await intent(resolver, {
      action: "RESOLVE",
      milestoneId: mid,
      payee: second.addr,
      awardPayeeUnits: "600000",
      decisionHash: decision.hash,
    });
    await intent(second, {
      action: "CLAIM",
      milestoneId: mid,
      payee: second.addr,
    });
    const final = await lead.request("/projects/" + project.id + "/settlement");
    report.summary = final.summary;
    assert.equal(final.summary.paid, "1600000");
    assert.equal(final.summary.refunded, "400000");
    report.projectId = project.id;
    await select(resolver, "Resolution file", project.id);
    assert.equal(
      await resolver.page
        .locator("nav")
        .getByRole("button", { name: "Escrow ledger", exact: true })
        .count(),
      0,
    );
    report.resolverNavigation = true;
    await resolver.page.screenshot({
      path: path.join(out, "resolver-chain.png"),
      fullPage: true,
    });
    report.status = "PASS";
    fs.writeFileSync(
      "docs/testing/frontend-chain.json",
      JSON.stringify(report, null, 2) + "\n",
    );
    console.log(JSON.stringify(report));
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
