import fs from 'node:fs';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {hashTypedData,recoverTypedDataAddress} from 'viem';
import {StandardMerkleTree} from '@openzeppelin/merkle-tree';
const f=JSON.parse(fs.readFileSync('packages/shared/fixtures/agreement-v1.json','utf8'));
const typed={...f.typedData,message:{...f.typedData.message,version:BigInt(f.manifest.version),signDeadline:BigInt(f.manifest.signDeadline)}};
test('EIP-712 signatures and odd milestone proofs match frozen shared vectors',async()=>{
  assert.equal(hashTypedData(typed),f.typedDigest);
  assert.equal(f.manifest.projectId.slice(0,42),f.manifest.client);
  for(const term of f.terms)assert(StandardMerkleTree.verify(f.termsRoot,f.termsTypes,term.values,term.proof));
  for(const [i,signature]of f.orderedSignatures.entries()){
    assert.equal((await recoverTypedDataAddress({...typed,signature})).toLowerCase(),f.orderedSigners[i]);
    assert.notEqual((await recoverTypedDataAddress({...typed,domain:{...typed.domain,chainId:44005},signature})).toLowerCase(),f.orderedSigners[i]);
  }
});
