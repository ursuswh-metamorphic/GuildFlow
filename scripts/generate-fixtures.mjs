import fs from 'node:fs';
import canonicalize from 'canonicalize';
import { StandardMerkleTree } from '@openzeppelin/merkle-tree';
import { encodeAbiParameters, keccak256, stringToHex } from 'viem';

const id = n => '0x' + n.toString(16).padStart(64, '0');
const address = n => '0x' + n.toString(16).padStart(40, '0');
const contents = ['Synthetic endpoint snapshot\n', 'Bằng chứng — café 👩‍💻\n', 'Synthetic test report\n'];
const evidence = contents.map((raw, i) => {
  const record = {
    schemaVersion:'1', evidenceId:id(i+10), projectId:id(1), milestoneId:id(2),
    taskId:'00000000-0000-4000-8000-000000000001', contributor:address(0x11),
    sourceType:'UPLOAD', sourceId:`synthetic:upload:${i}`, sourceRevision:'1', sourceActorId:null,
    observedAt:'1796000000', verificationLevel:'RECORDED',
    contentHash:keccak256(stringToHex(raw)), supersedes:null, summary:raw.trim()
  };
  const canonical = canonicalize(record);
  return {raw, record, canonical, recordHash:keccak256(stringToHex(canonical))};
});
const tree = StandardMerkleTree.of(evidence.map(e=>[e.recordHash]), ['bytes32']);
for (const [i, e] of evidence.entries()) {
  e.leaf = keccak256(keccak256(encodeAbiParameters([{type:'bytes32'}], [e.recordHash])));
  e.proof = tree.getProof(i);
}
const termsTypes = ['bytes32','uint256','bytes32','address','uint256','uint64','uint32','uint32','uint32','address[]','uint256[]','uint16[]'];
const terms = [id(1),'1',id(2),address(0x44),'180000000','1800000000','120','60','180',
  [address(0x11),address(0x22),address(0x33)],['72000000','63000000','45000000'],['5000','5000','5000']];
const termsTree = StandardMerkleTree.of([terms], termsTypes);
const fixture = {algorithm:'guildflow-jcs-keccak-oz-standard-v1', synthetic:true, evidence,
  evidenceRoot:tree.root, tree:tree.dump(), termsTypes, terms, termsLeaf:termsTree.root,
  singleEvidenceRoot:StandardMerkleTree.of([[evidence[0].recordHash]],['bytes32']).root};
fs.mkdirSync('packages/shared/fixtures',{recursive:true});
fs.writeFileSync('packages/shared/fixtures/hash-v1.json',JSON.stringify(fixture,null,2)+'\n');
