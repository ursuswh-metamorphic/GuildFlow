// Read-only fixed-scope database snapshots around an authorized synthetic retry.
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");
const receiver = JSON.parse(fs.readFileSync("docs/testing/webhook-current.json", "utf8")).appHookURL;
if (!/^https:\/\/[a-z0-9-]+\.trycloudflare\.com\/api\/v1\/webhooks\/github$/.test(receiver)) throw Error("Unexpected receiver");
const sql = `SELECT json_build_object(
  'inbox', (SELECT json_agg(json_build_object('status', status, 'attempts', attempts)) FROM webhook_inbox WHERE delivery_id = 'd812a8c4-ebeb-11f1-92da-7c1320f53577'),
  'evidenceRecords', (SELECT count(*) FROM evidence_records),
  'activeProjectGrants', (SELECT count(*) FROM github_integrations WHERE active)
);`;
function snapshot() {
  return JSON.parse(execFileSync("docker", ["exec", "guildflow-foundation-db-1", "psql", "-U", "guildflow", "-d", "guildflow", "-At", "-c", sql], { encoding: "utf8", timeout: 30000 }));
}
const before = snapshot();
if (before.inbox?.length !== 1) throw Error("Expected one persisted synthetic delivery");
const python = path.join(process.env.LOCALAPPDATA, "Temp/GuildFlow-phase0-20261129/backend/.venv/Scripts/python.exe");
const retry = JSON.parse(execFileSync(python, ["-m", "scripts.verify_github_redelivery", "--receiver", receiver, "--redeliver"], { cwd: "backend", encoding: "utf8", timeout: 90000 }));
const after = snapshot();
if (JSON.stringify(before) !== JSON.stringify(after)) throw Error("Retry changed durable counts");
const report = { kind: "ACTUAL_REDELIVERY_DURABLE_DEDUP", checkedAt: new Date().toISOString(), attemptId: retry.attemptId, guid: retry.guid, receiverURL: receiver, before, after, unchanged: true, transactionsSent: 0 };
fs.writeFileSync("docs/testing/github-redelivery-db.json", JSON.stringify(report, null, 2) + "\n");
console.log(JSON.stringify(report));
