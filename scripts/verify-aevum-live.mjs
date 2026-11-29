// Independent public read-only verification. No keystore, account signer or broadcast imports.
import fs from "node:fs";
import canonicalize from "canonicalize";
import {StandardMerkleTree} from "@openzeppelin/merkle-tree";
import {createPublicClient, http, keccak256, parseAbi, stringToHex} from "viem";
import {verifyNetwork} from "./aevum-deployment.mjs";
import {verifyDependency} from "./aevum-suite.mjs";
import {verifyAnchor} from "./verify-evidence.mjs";

const read = file => JSON.parse(fs.readFileSync(file, "utf8"));
const assert = (ok, message) => { if (!ok) throw Error(message); };
const run = read("docs/testing/aevum-live.json");
assert(run.kind === "ACTUAL_AEVUM_INTEGRATION" && run.chainId === 44005 && run.status === "PASS", "LIVE_RUN_INCOMPLETE");
const network = read("packages/blockchain/chains/aevum.json");
const client = createPublicClient({transport: http(network.rpcUrl, {timeout: 20000, retryCount: 1})});
await verifyNetwork(client);
const contracts = {};
for (const [name, file] of [["AgreementRegistry", "registry"], ["EvidenceRegistry", "evidence"], ["MilestoneEscrow", "escrow"]]) {
  const manifest = read(`deployments/aevum/${file}.json`);
  contracts[name] = await verifyDependency(client, manifest, name);
}
const rows = [];
let fees = 0n;
for (const [action, entry] of Object.entries(run.transactions)) {
  const receipt = await client.getTransactionReceipt({hash: entry.txHash});
  const tx = await client.getTransaction({hash: entry.txHash});
  const block = await client.getBlock({blockNumber: receipt.blockNumber});
  const unsigned = entry.unsigned;
  assert(receipt.status === "success" && block.hash === receipt.blockHash && receipt.blockHash === entry.receipt.blockHash, "NONCANONICAL_RECEIPT");
  assert(tx.from.toLowerCase() === unsigned.from && (tx.to ?? "").toLowerCase() === (unsigned.to ?? "") &&
    tx.input === unsigned.data && tx.nonce === unsigned.nonce && tx.value === BigInt(unsigned.value) &&
    tx.gas === BigInt(unsigned.gas) && tx.gasPrice === BigInt(unsigned.gasPrice), "TRANSACTION_MISMATCH");
  assert(await client.getBlockNumber() >= receipt.blockNumber + 1n, "INSUFFICIENT_CONFIRMATIONS");
  const fee = receipt.gasUsed * receipt.effectiveGasPrice;
  fees += fee;
  rows.push({action, txHash: entry.txHash, blockNumber: String(receipt.blockNumber),
    gasUsed: String(receipt.gasUsed), feeUnits: String(fee), explorer: `${network.explorerUrl}/tx/${entry.txHash}`});
}
assert(rows.length === 25, "UNEXPECTED_TRANSACTION_COUNT");
const head = await client.getBlockNumber();
const block = await client.getBlock({blockNumber: head - 1n});
const tokenAbi = parseAbi(["function balanceOf(address) view returns (uint256)",
  "function allowance(address,address) view returns (uint256)"]);
const escrowAbi = read("packages/blockchain/abi/MilestoneEscrow.json").abi;
const registryAbi = read("packages/blockchain/abi/AgreementRegistry.json").abi;
const evidenceAbi = read("packages/blockchain/abi/EvidenceRegistry.json").abi;
const call = (address, abi, functionName, args = []) => client.readContract({address, abi, functionName, args, blockNumber: block.number});
assert((await call(contracts.EvidenceRegistry, evidenceAbi, "agreementRegistry")).toLowerCase() === contracts.AgreementRegistry.toLowerCase(), "EVIDENCE_BINDING");
assert((await call(contracts.EvidenceRegistry, evidenceAbi, "anchorOperator")).toLowerCase() === "0x" + "00".repeat(20), "UNEXPECTED_OPERATOR");
for (const [method, expected] of [["token", network.token.address], ["agreementRegistry", contracts.AgreementRegistry], ["evidenceRegistry", contracts.EvidenceRegistry]]) {
  assert((await call(contracts.MilestoneEscrow, escrowAbi, method)).toLowerCase() === expected.toLowerCase(), "ESCROW_BINDING");
}
const wallets = {};
let native = 0n, tokens = 0n;
const expectedTokens = {deployer: 3000000n, client: 400000n, "contributor-1-lead": 800000n,
  "contributor-2": 300000n, "contributor-3": 500000n, resolver: 0n};
for (const [role, address] of Object.entries(run.wallets)) {
  const gas = await client.getBalance({address, blockNumber: block.number});
  const token = await call(network.token.address, tokenAbi, "balanceOf", [address]);
  assert(token === expectedTokens[role], "ROLE_TOKEN_BALANCE_MISMATCH");
  wallets[role] = {address, nativeUnits: String(gas), tokenUnits: String(token)};
  native += gas; tokens += token;
}
assert(native + fees === 10n ** 18n && tokens === 5000000n, "FAUCET_ASSET_CONSERVATION");
const counters = {};
for (const name of ["totalFunded", "totalOutstanding", "totalPaid", "totalRefunded"]) counters[name] = await call(contracts.MilestoneEscrow, escrowAbi, name);
const held = await call(network.token.address, tokenAbi, "balanceOf", [contracts.MilestoneEscrow]);
const allowance = await call(network.token.address, tokenAbi, "allowance", [run.wallets.client, contracts.MilestoneEscrow]);
assert(allowance === 0n, "UNEXPECTED_RESIDUAL_CLIENT_ALLOWANCE");
assert(counters.totalFunded === 2000000n && counters.totalPaid === 1600000n && counters.totalRefunded === 400000n && counters.totalOutstanding === 0n && held === 0n, "ESCROW_CONSERVATION");
const manifest = run.steps.reviewedManifest;
const fixture = read("packages/shared/fixtures/agreement-v1.json");
const tree = StandardMerkleTree.of(run.steps.candidate.terms.map(term => term.values), fixture.termsTypes);
const version = await call(contracts.AgreementRegistry, registryAbi, "getVersion", [run.chainProjectId, 1n]);
assert(version[0] === keccak256(stringToHex(canonicalize(manifest))) && version[1] === tree.root, "AGREEMENT_COMMITMENT");
assert(await call(contracts.AgreementRegistry, registryAbi, "activeVersion", [run.chainProjectId]) === 1n, "ACTIVE_VERSION");
const proofs = {};
for (const role of ["contributor-1-lead", "contributor-2", "contributor-3"]) {
  proofs[role] = await verifyAnchor(read(`docs/testing/aevum-proof-${role}.json`), client, {
    registry: contracts.EvidenceRegistry.toLowerCase(), registryCodeHash: run.deployment.EvidenceRegistry.codeHash,
    chainId: 44005, confirmations: 2});
}
assert((await client.getBlock({blockNumber: block.number})).hash === block.hash, "SNAPSHOT_REORGED");
const report = {kind: "INDEPENDENT_AEVUM_PUBLIC_READBACK", status: "PASS", checkedAt: new Date().toISOString(),
  chainId: 44005, snapshotBlock: String(block.number), snapshotHash: block.hash, contracts, wallets,
  fundedUnits: String(counters.totalFunded), paidUnits: String(counters.totalPaid), refundedUnits: String(counters.totalRefunded),
  outstandingUnits: String(counters.totalOutstanding), escrowBalanceUnits: String(held), clientAllowanceUnits: String(allowance), nativeFeesUnits: String(fees),
  totalNativeBalanceUnits: String(native), totalTokenBalanceUnits: String(tokens), proofs, transactions: rows,
  transactionsSent: 0, note: "Actual canonical public receipts and pinned balance readback. Two confirmations are not a finality guarantee. Synthetic RECORDED uploads do not prove authorship or GitHub provenance."};
fs.writeFileSync("docs/testing/aevum-independent-verification.json", JSON.stringify(report, null, 2) + "\n");
console.log(JSON.stringify({status: report.status, transactions: rows.length, fundedUnits: report.fundedUnits,
  paidUnits: report.paidUnits, refundedUnits: report.refundedUnits, outstandingUnits: report.outstandingUnits,
  nativeFeesUnits: report.nativeFeesUnits, transactionsSent: 0}));
