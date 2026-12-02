// Public-chain reads only. No signer, keystore, cookies or broadcast method.
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const { createPublicClient, http, parseAbi } = require(path.join(process.env.GUILDFLOW_BUILD, "node_modules/viem"));
(async () => {
  const original = JSON.parse(fs.readFileSync("docs/testing/aevum-live.json", "utf8"));
  const anchor = JSON.parse(fs.readFileSync("docs/testing/github-aevum-anchor.json", "utf8"));
  const verified = JSON.parse(fs.readFileSync("docs/testing/github-anchor-independent.json", "utf8"));
  const client = createPublicClient({ transport: http("https://rpc-test.qday.info", { retryCount: 1, timeout: 20000 }) });
  assert.equal(await client.getChainId(), 44005);
  assert(verified.anchorConfirmed);
  const block = await client.getBlock();
  const escrow = JSON.parse(fs.readFileSync("deployments/aevum/escrow.json", "utf8")).address;
  const roles = { ...original.wallets, browser: "0x2b019e2d429926a0c0678f13cae8818428cce800" };
  const abi = parseAbi(["function balanceOf(address) view returns (uint256)", "function allowance(address,address) view returns (uint256)"]);
  const balances = {};
  for (const [role, address] of Object.entries(roles)) {
    const [native, token] = await Promise.all([
      client.getBalance({ address, blockNumber: block.number }),
      client.readContract({ address: original.token, abi, functionName: "balanceOf", args: [address], blockNumber: block.number }),
    ]);
    balances[role] = { address, nativeUnits: String(native), tokenUnits: String(token) };
  }
  const escrowTokens = await client.readContract({ address: original.token, abi, functionName: "balanceOf", args: [escrow], blockNumber: block.number });
  const allowance = await client.readContract({ address: original.token, abi, functionName: "allowance", args: [roles.client, escrow], blockNumber: block.number });
  const fees = rows => Object.values(rows).reduce((sum, tx) => {
    assert.equal(tx.status, "CONFIRMED");
    return sum + BigInt(tx.receipt.gasUsed) * BigInt(tx.receipt.effectiveGasPrice);
  }, 0n);
  const initialFees = fees(original.transactions);
  const anchorFees = fees(anchor.transactions);
  const native = Object.values(balances).reduce((sum, row) => sum + BigInt(row.nativeUnits), 0n);
  const tokens = Object.values(balances).reduce((sum, row) => sum + BigInt(row.tokenUnits), escrowTokens);
  assert.equal(tokens, 5000000n, "Token total changed since recorded faucet baseline");
  assert.equal(native + initialFees + anchorFees, 10n ** 18n, "Native conservation needs external-transfer reconciliation");
  assert.equal(escrowTokens, 0n);
  assert.equal(allowance, 0n);
  assert.equal((await client.getBlock({ blockNumber: block.number })).hash, block.hash);
  const result = { kind: "POST_GITHUB_ANCHOR_PUBLIC_CONSERVATION", status: "PASS", chainId: 44005,
    snapshotBlock: String(block.number), snapshotHash: block.hash, balances,
    totalTokenUnits: String(tokens), remainingNativeUnits: String(native),
    originalFeesUnits: String(initialFees), additionalAnchorFeeUnits: String(anchorFees),
    totalFeesUnits: String(initialFees + anchorFees), escrowTokenUnits: "0", clientAllowanceUnits: "0",
    transactionsSentByVerifier: 0,
    feeEvidence: "Previously independently verified 25-receipt journal plus independently verified new anchor receipt; balances freshly read at one canonical block." };
  fs.writeFileSync("docs/testing/post-anchor-conservation.json", JSON.stringify(result, null, 2) + "\n");
  console.log(JSON.stringify(result));
})().catch(error => { console.error("PUBLIC_CONSERVATION_CHECK_FAILED: " + error.name); process.exitCode = 1; });
