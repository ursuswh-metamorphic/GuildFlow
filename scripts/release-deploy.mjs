import fs from 'node:fs';
import assert from 'node:assert/strict';
import {randomBytes} from 'node:crypto';
import {createPublicClient,http,keccak256} from 'viem';
const client=createPublicClient({transport:http('http://127.0.0.1:8545')});
for(let attempt=0;;attempt++) {
  try {assert.equal(await client.getChainId(),31337);break;}
  catch(error) {if(attempt>=30) throw error;await new Promise(r=>setTimeout(r,1000));}
}
const file='/release/deployment.json';
if(fs.existsSync(file)) {
  const deployment=JSON.parse(fs.readFileSync(file,'utf8'));
  assert.equal(deployment.chainId,31337);
  for(const name of ['registry','evidence','escrow'])
    assert.equal(keccak256(await client.getCode({address:deployment[name]})),deployment[name+'CodeHash'],'Demo chain/config mismatch; preserve volumes and investigate');
  assert.ok(fs.existsSync('/release/evidence.key'),'Do not silently replace a missing encryption key');
  console.log('Existing isolated local deployments verified; no redeployment');
} else {
  await import('./deploy-local-registry.mjs');
  fs.copyFileSync('docs/testing/registry-local-deployment.json',file,fs.constants.COPYFILE_EXCL);
  fs.writeFileSync('/release/evidence.key',randomBytes(32).toString('base64'),{flag:'wx',mode:0o600});
  fs.chownSync('/release/evidence.key',10001,10001);
  fs.chownSync('/release',10001,10001);
}
