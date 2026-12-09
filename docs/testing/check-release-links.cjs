// Repository-local release documentation links only; no network or credentials.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const files = ['README.md','NOTICE.md','docs/STATUS.md','docs/FINAL_RELEASE_REPORT.md',
  'docs/ai/ARCHITECTURE.md','docs/ai/EVALUATION_RESULTS.md',
  'docs/testing/FINAL_RELEASE_VERIFICATION.md','docs/testing/FINAL_P0_ACCEPTANCE.md',
  'docs/testing/FRONTEND_RESULTS.md','docs/operations/PRODUCTION_DEPLOYMENT.md',
  'docs/operations/REPRODUCIBLE_DOCKER_DEMO.md','docs/operations/FINAL_DEMO_RUNBOOK.md',
  'docs/security/FINAL_AGENT_SECURITY_REVIEW.md','docs/security/PUBLICATION_REVIEW.md',
  'docs/design/release/VISUAL_REVIEW.md',
  ...fs.readdirSync('docs/submission').filter(n=>n.endsWith('.md')).map(n=>'docs/submission/'+n)];
const missing=[]; let checked=0;
for(const file of files) {
  const source=fs.readFileSync(file,'utf8');
  for(const match of source.matchAll(/!?\[[^\]]*\]\(([^\s)]+)(?:\s+"[^"]*")?\)/g)) {
    const href=match[1].replace(/^<|>$/g,'');
    if(/^(?:[a-z][a-z0-9+.-]*:|#)/i.test(href)) continue;
    const target=decodeURIComponent(href.split('#')[0]);
    checked++;
    if(!fs.existsSync(path.resolve(path.dirname(file),target))) missing.push({file,target});
  }
}
console.log(JSON.stringify({files:files.length,localLinks:checked,missing}));
assert.deepEqual(missing,[],'Release documentation contains missing local link targets');
