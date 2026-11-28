import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import canonicalize from 'canonicalize';
import {StandardMerkleTree} from '@openzeppelin/merkle-tree';
import {keccak256,stringToHex} from 'viem';
const f=JSON.parse(fs.readFileSync('packages/shared/fixtures/hash-v1.json','utf8'));

test('JCS and Unicode raw-byte digest match frozen vectors',()=>{
  for(const e of f.evidence){
    assert.equal(canonicalize(e.record),e.canonical);
    assert.equal(keccak256(stringToHex(e.canonical)),e.recordHash);
    assert.equal(keccak256(stringToHex(e.raw)),e.record.contentHash);
    assert.notEqual(keccak256(stringToHex(e.raw+' ')),e.record.contentHash);
  }
});
test('OZ odd-leaf and single-leaf proofs reject tampering',()=>{
  const tree=StandardMerkleTree.load(f.tree);
  assert.equal(tree.root,f.evidenceRoot);
  for(const e of f.evidence){
    assert(StandardMerkleTree.verify(f.evidenceRoot,['bytes32'],[e.recordHash],e.proof));
    assert(!StandardMerkleTree.verify(f.evidenceRoot,['bytes32'],['0x'+'ff'.repeat(32)],e.proof));
  }
  assert.equal(f.singleEvidenceRoot,f.evidence[0].leaf);
});
test('terms encode exact Solidity widths and all signed fields',()=>{
  assert.equal(StandardMerkleTree.of([f.terms],f.termsTypes).root,f.termsLeaf);
  for(let i=0;i<f.terms.length;i++){
    const changed=structuredClone(f.terms);
    if(Array.isArray(changed[i])) changed[i][0]=i===9?'0x'+'55'.repeat(20):'1';
    else changed[i]=[0,2].includes(i)?'0x'+'55'.repeat(32):i===3?'0x'+'55'.repeat(20):'2';
    assert.notEqual(StandardMerkleTree.of([changed],f.termsTypes).root,f.termsLeaf);
  }
});
