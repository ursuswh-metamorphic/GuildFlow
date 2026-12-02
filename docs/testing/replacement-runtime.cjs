// Read only counts/checkpoints; never read auth, snapshot bytes or credentials.
const {execFileSync} = require("node:child_process");
const fs = require("node:fs"), assert = require("node:assert/strict");
const phase = process.argv[2];
assert(["before","after"].includes(phase));
const sql = `SELECT json_build_object('migration',(SELECT version_num FROM alembic_version),
 'agreements',(SELECT count(*) FROM agreements),'evidence',(SELECT count(*) FROM evidence_records),
 'intents',(SELECT count(*) FROM tx_intents),'events',(SELECT count(*) FROM chain_events));`;
const snapshot = JSON.parse(execFileSync("docker",["exec","guildflow-foundation-db-1","psql","-U","guildflow","-d","guildflow","-At","-c",sql],{encoding:"utf8",timeout:30000}));
const output = "docs/testing/replacement-runtime.json";
if(phase==="before")fs.writeFileSync(output,JSON.stringify({before:snapshot},null,2)+"\n");
else {
 const result=JSON.parse(fs.readFileSync(output,"utf8"));
 assert.equal(snapshot.migration,"0008");
 const {migration,...counts}=snapshot, {migration:previous,...original}=result.before;
 assert.deepEqual(counts,original);
 result.after=snapshot;result.existingHistoryCountsPreserved=true;result.checkedAt=new Date().toISOString();
 fs.writeFileSync(output,JSON.stringify(result,null,2)+"\n");
}
console.log(JSON.stringify({phase,snapshot}));
