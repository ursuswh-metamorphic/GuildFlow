// Exact existing runtime pins, official OSV API; no application or private data.
const fs = require('node:fs');
(async () => {
  const previous = JSON.parse(fs.readFileSync('docs/testing/final-python-audit.json'));
  const queries = previous.dependencies.map(({name,version}) => ({package:{name,ecosystem:'PyPI'},version}));
  const response = await fetch('https://api.osv.dev/v1/querybatch', {
    method:'POST', headers:{'content-type':'application/json'},
    body:JSON.stringify({queries}), signal:AbortSignal.timeout(60000)
  });
  if(!response.ok)throw Error('OSV query failed HTTP '+response.status);
  const {results} = await response.json();
  if(results.length!==queries.length)throw Error('Incomplete advisory response');
  const report = {kind:'ACTUAL_OFFICIAL_OSV_RUNTIME_PIN_QUERY',checkedAt:new Date().toISOString(),
    endpoint:'https://api.osv.dev/v1/querybatch',
    dependencies:previous.dependencies.map(({name,version},i)=>({name,version,vulns:results[i].vulns||[]})),
    limits:['Runtime pins unchanged from prior audit; does not audit source behavior or Docker OS packages.']};
  fs.writeFileSync('docs/testing/remaining-python-advisory.json',JSON.stringify(report,null,2)+'\n');
  const findings=report.dependencies.flatMap(x=>x.vulns);
  console.log(JSON.stringify({runtimePins:queries.length,advisoryRecords:findings.length}));
  if(findings.length)process.exitCode=1;
})().catch(error=>{console.error(error.message);process.exitCode=1;});
