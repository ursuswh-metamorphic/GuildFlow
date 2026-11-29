// Golden-vector checks of the exact browser signing and integrity functions.
const fs = require("node:fs"),
  path = require("node:path"),
  assert = require("node:assert/strict");
const stage = process.env.GUILDFLOW_BUILD;
const ts = require(path.join(stage, "node_modules/typescript"));
const Module = require("node:module");
const source = fs.readFileSync("apps/web/lib/wallet.ts", "utf8");
const filename = path.join(stage, "browser-commitments.cjs");
const code = ts.transpileModule(source, {
  compilerOptions: {
    module: ts.ModuleKind.CommonJS,
    target: ts.ScriptTarget.ES2022,
  },
}).outputText;
const mod = new Module(filename, module);
mod.filename = filename;
mod.paths = Module._nodeModulePaths(stage);
mod._compile(code, filename);
const { verifyAgreement } = mod.exports;
const v = JSON.parse(
  fs.readFileSync("packages/shared/fixtures/agreement-v1.json", "utf8"),
);
const a = { ...v, canonicalManifest: v.canonical, typedDigest: v.typedDigest };
const p = {
  chainId: 31337,
  chainProjectId: v.manifest.projectId,
  registry: v.manifest.registry,
  escrow: v.manifest.escrow,
};
assert(verifyAgreement(a, p));
for (const field of ["manifestHash", "termsRoot", "partiesHash", "typedDigest"])
  assert.throws(() =>
    verifyAgreement({ ...a, [field]: "0x" + "f".repeat(64) }, p),
  );
const changed = structuredClone(a);
changed.manifest.milestones[0].allocations[0].amount = "1";
assert.throws(() => verifyAgreement(changed, p));
assert.throws(() => verifyAgreement(a, { ...p, chainId: 44005 }));
const domain = structuredClone(a);
domain.typedData.domain.verifyingContract = "0x" + "a".repeat(40);
assert.throws(() => verifyAgreement(domain, p));
console.log(
  "Browser agreement verification: golden vector plus 7 tamper/domain rejections passed.",
);
