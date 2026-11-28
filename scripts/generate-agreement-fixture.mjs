import fs from 'node:fs';
import canonicalize from 'canonicalize';
import {StandardMerkleTree} from '@openzeppelin/merkle-tree';
import {encodeAbiParameters,hashTypedData,keccak256,stringToHex} from 'viem';
import {privateKeyToAccount} from 'viem/accounts';
// Publicly reproducible synthetic signing material. Never use these identities on a public chain.
const identity=label=>privateKeyToAccount(keccak256(stringToHex('GuildFlow PUBLIC TEST FIXTURE / '+label)));
const client=identity('client');const resolver=identity('resolver');
const contributors=['one','two','three'].map(identity).sort((a,b)=>a.address.toLowerCase().localeCompare(b.address.toLowerCase()));
const address=n=>'0x'+n.toString(16).padStart(40,'0');
const id=n=>'0x'+n.toString(16).padStart(64,'0');
const manifest={schemaVersion:'1',chainId:'31337',registry:address(0x4455),escrow:address(0x6688),
  projectId:client.address.toLowerCase()+'1234567890abcdef12345678',version:'1',prevHash:id(0),
  client:client.address.toLowerCase(),contributors:contributors.map(a=>a.address.toLowerCase()),
  resolver:resolver.address.toLowerCase(),title:'Synthetic café assistant',scope:'Bằng chứng — café 👩‍💻',
  acceptanceCriteria:'Reviewed API and reproducible report',signDeadline:'1800000000',
  milestones:[1,2,3].map(n=>({milestoneId:id(n),title:`Milestone ${n}`,scope:'Synthetic agreed work',
    acceptanceCriteria:'Review committed bytes',token:address(0x9900),budget:'180000000',
    submissionDeadline:'1800100000',reviewSeconds:'120',challengeSeconds:'60',resolutionSeconds:'180',
    allocations:contributors.map((a,i)=>({payee:a.address.toLowerCase(),amount:['72000000','63000000','45000000'][i],fallbackPayeeBps:'5000'}))}))};
const canonical=canonicalize(manifest);
const manifestHash=keccak256(stringToHex(canonical));
const partiesHash=keccak256(encodeAbiParameters([{type:'address'},{type:'address[]'},{type:'address'}],[manifest.client,manifest.contributors,manifest.resolver]));
const termsTypes=['bytes32','uint256','bytes32','address','uint256','uint64','uint32','uint32','uint32','address[]','uint256[]','uint16[]'];
const values=manifest.milestones.map(m=>[manifest.projectId,manifest.version,m.milestoneId,m.token,m.budget,m.submissionDeadline,m.reviewSeconds,m.challengeSeconds,m.resolutionSeconds,m.allocations.map(a=>a.payee),m.allocations.map(a=>a.amount),m.allocations.map(a=>a.fallbackPayeeBps)]);
const tree=StandardMerkleTree.of(values,termsTypes);
const types={Agreement:[{name:'projectId',type:'bytes32'},{name:'version',type:'uint256'},
  {name:'prevHash',type:'bytes32'},{name:'manifestHash',type:'bytes32'},{name:'termsRoot',type:'bytes32'},
  {name:'partiesHash',type:'bytes32'},{name:'signDeadline',type:'uint256'}]};
const typedData={domain:{name:'GuildFlow Agreement',version:'1',chainId:31337,verifyingContract:manifest.registry},types,primaryType:'Agreement',
  message:{projectId:manifest.projectId,version:'1',prevHash:manifest.prevHash,manifestHash,termsRoot:tree.root,partiesHash,signDeadline:manifest.signDeadline}};
const forViem={...typedData,message:{...typedData.message,version:1n,signDeadline:1800000000n}};
const ordered=[client,...contributors,resolver];
const orderedSignatures=[];for(const account of ordered)orderedSignatures.push(await account.signTypedData(forViem));
const result={synthetic:true,algorithm:'guildflow-agreement-v1',manifest,canonical,manifestHash,partiesHash,
  termsRoot:tree.root,termsTypes,terms:values.map((value,i)=>({milestoneId:manifest.milestones[i].milestoneId,values:value,
    leaf:keccak256(keccak256(encodeAbiParameters(termsTypes.map(type=>({type})),value))),proof:tree.getProof(i)})),
  typedData,typedDigest:hashTypedData(forViem),orderedSigners:ordered.map(a=>a.address.toLowerCase()),orderedSignatures};
fs.writeFileSync('packages/shared/fixtures/agreement-v1.json',JSON.stringify(result,null,2)+'\n');
