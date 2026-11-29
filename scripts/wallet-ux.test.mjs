// Explicit EIP-1193 failure fixtures; not MetaMask or public-chain acceptance.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import { createRequire } from "node:module";
import ts from "typescript";
const require = createRequire(import.meta.url);
function wallet(request) {
  const exports = {};
  vm.runInNewContext(
    ts.transpileModule(fs.readFileSync("apps/web/lib/wallet.ts", "utf8"), {
      compilerOptions: {
        target: ts.ScriptTarget.ES2022,
        module: ts.ModuleKind.CommonJS,
        esModuleInterop: true,
      },
    }).outputText,
    {
      exports,
      require,
      window: { ethereum: { request }, confirm: () => true },
    },
  );
  return exports;
}
const from = "0x" + "11".repeat(20);
const tx = {
  chainId: 31337,
  expectedFrom: from,
  to: "0x" + "22".repeat(20),
  data: "0x1234",
  value: "0",
  gasEstimate: "21000",
  summary: {},
};
test("wallet rejection is explicit", async () => {
  const w = wallet(async () => {
    throw { code: 4001 };
  });
  await assert.rejects(w.account(31337), /rejected/);
});
test("wrong chain never requests a transaction", async () => {
  const calls = [];
  const w = wallet(async ({ method }) => {
    calls.push(method);
    return method === "eth_requestAccounts" ? [from] : "0xabe5";
  });
  await assert.rejects(w.sendTransaction(tx), /Switch your wallet/);
  assert(!calls.includes("eth_sendTransaction"));
});
test("insufficient gas balance never requests a transaction", async () => {
  const calls = [];
  const w = wallet(async ({ method }) => {
    calls.push(method);
    return {
      eth_requestAccounts: [from],
      eth_chainId: "0x7a69",
      eth_getBalance: "0x0",
      eth_gasPrice: "0x1",
    }[method];
  });
  await assert.rejects(w.sendTransaction(tx), /Insufficient native gas/);
  assert(!calls.includes("eth_sendTransaction"));
});
test("failed simulation never requests a transaction", async () => {
  const calls = [];
  const w = wallet(async ({ method }) => {
    calls.push(method);
    if (method === "eth_call") throw { message: "execution reverted" };
    return {
      eth_requestAccounts: [from],
      eth_chainId: "0x7a69",
      eth_getBalance: "0xffffff",
      eth_gasPrice: "0x1",
    }[method];
  });
  await assert.rejects(w.sendTransaction(tx), /unavailable/);
  assert(!calls.includes("eth_sendTransaction"));
});
