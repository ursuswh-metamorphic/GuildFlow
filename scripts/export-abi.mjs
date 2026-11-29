import fs from 'node:fs';
fs.mkdirSync('packages/blockchain/abi',{recursive:true});
const events = {};
for(const name of ['ProtocolHarness','MockToken','AgreementRegistry','EvidenceRegistry','MilestoneEscrow']){
  const a=JSON.parse(fs.readFileSync(`contracts/out/${name}.sol/${name}.json`,'utf8'));
  fs.writeFileSync(`packages/blockchain/abi/${name}.json`,JSON.stringify({testOnly:['ProtocolHarness','MockToken'].includes(name),compiler:'0.8.30',evmTarget:'paris',abi:a.abi},null,2)+'\n');
  if (!['ProtocolHarness','MockToken'].includes(name)) events[name] = a.abi.filter(item=>item.type==='event');
}
fs.mkdirSync('backend/app/reconciliation',{recursive:true});
fs.writeFileSync('backend/app/reconciliation/events.json', JSON.stringify(events,null,2)+'\n');
