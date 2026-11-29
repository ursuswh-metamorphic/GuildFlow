import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import ts from "typescript";
const exports = {};
vm.runInNewContext(
  ts.transpileModule(fs.readFileSync("apps/web/lib/authoring.ts", "utf8"), {
    compilerOptions: {
      target: ts.ScriptTarget.ES2022,
      module: ts.ModuleKind.CommonJS,
    },
  }).outputText,
  { exports },
);
test("human token amounts preserve all six decimals", () => {
  assert.equal(exports.tokenUnits("72.000001"), "72000001");
  assert.equal(exports.tokenUnits("0.000001"), "1");
  assert.equal(exports.tokenUnits("0"), "0");
});
for (const value of ["1e6", "01", "-1", "1.0000001", " 1", "1,000"])
  test("reject ambiguous amount " + value, () =>
    assert.throws(() => exports.tokenUnits(value)),
  );
test("uint256 limit is enforced without floating point", () => {
  const max = (1n << 256n) - 1n;
  assert.equal(
    exports.tokenUnits(exports.decimalUnits(max.toString())),
    max.toString(),
  );
  assert.throws(() =>
    exports.tokenUnits(exports.decimalUnits((max + 1n).toString())),
  );
});
test("fallback percentages and signed duration boundaries", () => {
  assert.equal(exports.percentBps("50.01"), "5001");
  assert.equal(exports.percentBps("100"), "10000");
  assert.throws(() => exports.percentBps("100.01"));
  assert.throws(() => exports.percentBps("50.001"));
  assert.equal(exports.duration("30", "86400", 2592000), "2592000");
  assert.throws(() => exports.duration("31", "86400", 2592000));
  assert.throws(() => exports.duration("0", "1", 2592000));
});
test("newest loaded unfunded revision wins and funded scope stays pinned", () => {
  const active = {
    milestones: [
      { milestoneId: "a", scope: "funded" },
      { milestoneId: "b", scope: "old" },
    ],
  };
  const result = exports.milestoneSet(
    active,
    [
      { revision: 3, milestone: { milestoneId: "b", scope: "new" } },
      { revision: 1, milestone: { milestoneId: "b", scope: "old" } },
      { revision: 9, milestone: { milestoneId: "a", scope: "attack" } },
    ],
    new Set(["a"]),
  );
  assert.equal(result[0].scope, "funded");
  assert.equal(result[1].scope, "new");
});
