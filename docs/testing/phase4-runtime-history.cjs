// Read counts/content digests only. No rows, auth data, signatures or secrets are exported.
const {execFileSync} = require("node:child_process");
const fs = require("node:fs"), assert = require("node:assert/strict");
const phase = process.argv[2];
assert(["before", "after"].includes(phase));
const tables = ["agreements", "signatures", "evidence_records", "evidence_batches", "evidence_proofs", "tx_intents", "tx_broadcasts", "chain_events"];
const pieces = tables.map(t => `'${t}',(SELECT json_build_object('count',count(*),'digest',md5(coalesce(string_agg(to_jsonb(r)::text,E'\\n' ORDER BY to_jsonb(r)::text),''))) FROM ${t} r)`);
const sql = `SELECT json_build_object('migration',(SELECT version_num FROM alembic_version),'history',json_build_object(${pieces.join(",")}));`;
const snapshot = JSON.parse(execFileSync("docker", ["exec", "guildflow-foundation-db-1", "psql", "-U", "guildflow", "-d", "guildflow", "-At", "-c", sql], {encoding:"utf8",timeout:30000}));
const output = "docs/testing/phase4-history.json";
if (phase === "before") {
  assert.equal(snapshot.migration, "0008");
  fs.writeFileSync(output, JSON.stringify({before:snapshot},null,2)+"\n");
} else {
  const evidence = JSON.parse(fs.readFileSync(output,"utf8"));
  assert.equal(snapshot.migration, "0009");
  assert.deepEqual(snapshot.history,evidence.before.history);
  fs.writeFileSync(output, JSON.stringify({...evidence,after:snapshot,historyPreserved:true},null,2)+"\n");
}
console.log(JSON.stringify({phase,migration:snapshot.migration,counts:Object.fromEntries(Object.entries(snapshot.history).map(([t,v])=>[t,v.count]))}));
