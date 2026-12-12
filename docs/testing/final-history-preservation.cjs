// Metadata/content digests only; never exports rows, signatures, auth tokens or evidence bytes.
const {execFileSync}=require('node:child_process');
const fs=require('node:fs'),assert=require('node:assert/strict');
const tables=['agreements','signatures','evidence_records','evidence_batches','evidence_proofs','tx_intents','tx_broadcasts','chain_events'];
const parts=tables.map(t=>`'${t}',(SELECT json_build_object('count',count(*),'digest',md5(coalesce(string_agg(to_jsonb(r)::text,E'\\n' ORDER BY to_jsonb(r)::text),''))) FROM ${t} r)`);
const sql=`SELECT json_build_object('migration',(SELECT version_num FROM alembic_version),'history',json_build_object(${parts.join(',')}));`;
const current=JSON.parse(execFileSync('docker',['exec','guildflow-foundation-db-1','psql','-U','guildflow','-d','guildflow','-At','-c',sql],{encoding:'utf8',timeout:30000}));
const baseline=JSON.parse(fs.readFileSync('docs/testing/phase4-history.json','utf8')).after;
const expectedMigration=process.argv[2]||'0009';assert.match(expectedMigration,/^\d{4}$/);
assert.equal(current.migration,expectedMigration);assert.deepEqual(current.history,baseline.history);
const report={kind:'ORIGINAL_FOUNDATION_HISTORY_DIGEST_READBACK',checkedAt:new Date().toISOString(),baseline:'phase4-history.json after migration 0009',current,historyPreserved:true,rowsExported:0};
const output=process.argv.find(arg=>arg.startsWith('--output='))?.slice(9)||'final-history-preservation.json';
assert.match(output,/^[a-z0-9-]+\.json$/);
fs.writeFileSync('docs/testing/'+output,JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({historyPreserved:true,migration:current.migration,counts:Object.fromEntries(Object.entries(current.history).map(([k,v])=>[k,v.count]))}));
