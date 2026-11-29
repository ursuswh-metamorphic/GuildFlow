import {spawnSync} from 'node:child_process';
// Generated outputs are checked independently of Git so this works before a first commit too.
import fs from 'node:fs';
const files=['packages/shared/openapi.json','packages/shared/protocol.openapi.json','packages/shared/api.d.ts','packages/shared/protocol.d.ts','packages/shared/fixtures/hash-v1.json','packages/shared/fixtures/agreement-v1.json','packages/blockchain/abi/ProtocolHarness.json','packages/blockchain/abi/MockToken.json','packages/blockchain/abi/AgreementRegistry.json','packages/blockchain/abi/EvidenceRegistry.json','packages/blockchain/abi/MilestoneEscrow.json'];
files.push('backend/app/reconciliation/events.json');
const before=files.map(f=>fs.readFileSync(f,'utf8'));
const run=(cmd,args,cwd=process.cwd())=>{
  const r=spawnSync(cmd,args,{cwd,stdio:'inherit',shell:process.platform==='win32'});
  if(r.status!==0) process.exit(r.status??1);
};
run('uv',['run','--frozen','python','-m','scripts.export_schemas'],process.cwd()+'/backend');
run('npm',['run','generate:types']);
run('npm',['run','generate:fixtures']);
run('npm',['run','generate:abi']);
const stale=files.filter((f,i)=>before[i]!==fs.readFileSync(f,'utf8'));
if(stale.length) throw new Error('Generated artifacts were stale: '+stale.join(', '));
console.log('OpenAPI, protocol types, ABI and golden vectors are current.');
