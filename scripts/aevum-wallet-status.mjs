// Public read-only operator check. No signing account, keystore or broadcast method is loaded.
import fs from "node:fs";
import path from "node:path";
import { createPublicClient, formatUnits, http, parseAbi } from "viem";
import { verifyNetwork } from "./aevum-deployment.mjs";

const network = JSON.parse(fs.readFileSync("packages/blockchain/chains/aevum.json", "utf8"));
const manifest = JSON.parse(fs.readFileSync("deployments/aevum/wallets.public.json", "utf8"));
const roles = ["deployer", "client", "contributor-1-lead", "contributor-2", "contributor-3", "resolver"];
if (manifest.chainId !== network.chainId || manifest.wallets.length !== roles.length ||
    new Set(manifest.wallets.map(w => w.address.toLowerCase())).size !== roles.length ||
    roles.some(role => manifest.wallets.filter(w => w.role === role).length !== 1) ||
    manifest.wallets.some(w => !/^0x[0-9a-fA-F]{40}$/.test(w.address))) {
  throw Error("Expected six distinct public GuildFlow Aevum wallet roles");
}
const client = createPublicClient({ transport: http(network.rpcUrl, { timeout: 20000, retryCount: 1 }) });
await verifyNetwork(client);
const block = await client.getBlock();
const abi = parseAbi(["function balanceOf(address) view returns (uint256)"]);
const wallets = await Promise.all(manifest.wallets.map(async wallet => {
  const [gas, token, code, nonce] = await Promise.all([
    client.getBalance({ address: wallet.address, blockNumber: block.number }),
    client.readContract({ address: network.token.address, abi, functionName: "balanceOf", args: [wallet.address], blockNumber: block.number }),
    client.getCode({ address: wallet.address, blockNumber: block.number }),
    client.getTransactionCount({ address: wallet.address, blockNumber: block.number }),
  ]);
  if (code && code !== "0x") throw Error("Dedicated test role is not an EOA");
  return { ...wallet, nativeUnits: String(gas), tQDAY: formatUnits(gas, 18), tokenUnits: String(token), tUSD8: formatUnits(token, 6), nonce };
}));
if ((await client.getBlock({ blockNumber: block.number })).hash !== block.hash) {
  throw Error("Canonical block changed; repeat the read-only balance check");
}
const report = { kind: "AEVUM_PUBLIC_WALLET_BALANCES", checkedAt: new Date().toISOString(), chainId: network.chainId,
  blockNumber: String(block.number), blockHash: block.hash, token: network.token.address, wallets,
  transactionsSent: 0, note: "Actual pinned-block public balances only. No faucet claim, signing or deployment." };
const output = "docs/testing/aevum-wallet-balances.json";
fs.mkdirSync(path.dirname(output), { recursive: true });
fs.writeFileSync(output, JSON.stringify(report, null, 2) + "\n");
console.log(JSON.stringify(report));
