// Aggregate recorded responses only. No provider calls or credential reads.
const fs = require('node:fs'), assert = require('node:assert/strict');
const read = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const first = read('docs/testing/phase4-groq-smoke-first-failure.json');
const second = read('docs/testing/phase4-groq-smoke-second-failure.json');
const third = read('docs/testing/phase4-groq-smoke.json');
const diagnostic = read('docs/testing/phase4-project-grounding-diagnostic.json');
const evaluation = read('docs/ai/runs/groq-b2-free.json');
const followup = read('docs/ai/runs/groq-grounding-followup-free.json');
const project = [first, second, third, diagnostic];
const synthetic = [...evaluation.runs, followup];
const all = [...project, ...synthetic];
const sum = (records, key) => records.reduce((total, row) => total + (row.trace[key] || 0), 0);
assert.equal(sum(project, 'requests'), 7);
assert.equal(sum(synthetic, 'requests'), 4);
assert.equal(BigInt(third.financialState.summary.paid) + BigInt(third.financialState.summary.refunded), BigInt(third.financialState.summary.budget));
const report = {
  kind:'RECORDED_REAL_GROQ_RESPONSES_AND_OWNER_AUTHORIZATION',
  model:'openai/gpt-oss-120b', endpoint:'https://api.groq.com/openai/v1',
  accountPlanEvidence:'OWNER_REPORTED_FREE_PLAN; agent browser was not authenticated',
  authorizedPaidSpendUSD:0, planUpgradePerformed:false, billingReceiptVerified:false,
  authorizedRequests:{project:7, synthetic:4, total:11},
  observedRequests:{project:sum(project,'requests'), synthetic:sum(synthetic,'requests'), total:sum(all,'requests')},
  reportedInputTokens:sum(all,'inputTokens'), reportedOutputTokens:sum(all,'outputTokens'),
  usageComplete:all.every(row=>row.trace.usageComplete),
  missingUsage:'The HTTP 413 project request supplied no usage; aggregate tokens are reported lower bounds, not a billed total',
  projectAttempts:project.map(row=>({jobId:row.jobId||null, promptVersion:row.promptVersion, status:row.status, errorCode:row.errorCode||null, requests:row.trace.requests})),
  successfulFullProjectPipelines:0,
  finalDiagnostic:{candidateOrigin:diagnostic.candidateOrigin, assessment:diagnostic.assessments?.[0]?.status, completePipeline:false},
  evaluation:{modes:['B2'], result:'FAILED', scopeFromActualExtraction:evaluation.runs[0].stageOutputs.find(s=>s.task==='extract')?.output.scope.label,
    semanticGroundingFailurePreserved:true, baselineComparisonComplete:false, metrics:null},
  publicTransactionsSent:0, proposalsOrVotesSubmitted:0,
  financialStateUnchanged:third.financialStateUnchanged, financialSummary:third.financialState.summary,
  runtimeProviderPausedAfterAllowance:true,
};
fs.writeFileSync('docs/testing/phase4-groq-budget.json', JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify(report));
