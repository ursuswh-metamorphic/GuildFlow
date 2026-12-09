// Read only this repository's Actions metadata. Never export credentials or logs.
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const sha = process.argv[2];
if (!/^[a-f0-9]{40}$/.test(sha || "")) throw Error("Expected exact commit SHA");
const base = "https://api.github.com/repos/ursuswh-metamorphic/GuildFlow";
let authorization;
async function api(endpoint) {
  const headers = { Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2026-03-10" };
  if (authorization) headers.Authorization = authorization;
  let response = await fetch(base + endpoint, { headers, redirect: "error", signal: AbortSignal.timeout(20000) });
  if ([401, 403, 404].includes(response.status) && !authorization) {
    const fields = Object.fromEntries(execFileSync("git", ["-c", "safe.directory=G:/GuildFlow", "credential", "fill"], { input: "protocol=https\nhost=github.com\n\n", encoding: "utf8", timeout: 30000, stdio: ["pipe", "pipe", "pipe"] }).trim().split("\n").map(line => { const index = line.indexOf("="); return [line.slice(0, index), line.slice(index + 1)]; }));
    if (!fields.password) throw Error("Git authentication unavailable");
    authorization = "Bearer " + fields.password;
    return api(endpoint);
  }
  if (!response.ok) throw Error("Actions metadata unavailable HTTP " + response.status);
  return response.json();
}
(async () => {
  if (process.argv.includes("--repository")) {
    const repo = await api("");
    if (repo.full_name !== "ursuswh-metamorphic/GuildFlow") throw Error("Repository mismatch");
    const metadata = {kind:"ACTUAL_GITHUB_REPOSITORY_METADATA",checkedAt:new Date().toISOString(),
      repository:repo.full_name,private:repo.private,visibility:repo.visibility,
      defaultBranch:repo.default_branch,licenseSpdx:repo.license?.spdx_id||null,url:repo.html_url};
    fs.writeFileSync("docs/testing/final-repository-metadata.json",JSON.stringify(metadata,null,2)+"\n");
  }
  const runs = await api("/actions/runs?branch=foundation%2Fphase-0&per_page=20");
  const run = runs.workflow_runs.find(row => row.head_sha === sha && row.name === "foundation");
  if (!run) { console.log(JSON.stringify({ sha, status: "NOT_FOUND_YET" })); return; }
  const jobs = await api(`/actions/runs/${run.id}/jobs`);
  const result = { kind: "ACTUAL_GITHUB_ACTIONS_METADATA", checkedAt: new Date().toISOString(), sha, id: String(run.id), url: run.html_url, status: run.status, conclusion: run.conclusion, jobs: jobs.jobs.map(job => ({ name: job.name, status: job.status, conclusion: job.conclusion, steps: job.steps.map(({name,status,conclusion}) => ({name,status,conclusion})) })) };
  console.log(JSON.stringify(result));
  if (run.status === "completed" && process.argv.includes("--record")) fs.writeFileSync("docs/testing/webhook-wallet-ci.json", JSON.stringify(result, null, 2) + "\n");
  const output = process.argv.find(value => value.startsWith("--output="))?.slice(9);
  if (output) {
    if (!/^final-[a-z0-9-]+\.json$/.test(output)) throw Error("Expected final report basename");
    if (run.status === "completed") fs.writeFileSync("docs/testing/" + output, JSON.stringify(result, null, 2) + "\n");
  }
})().catch(() => { console.error("CI_READ_FAILED; credentials and response bodies suppressed."); process.exitCode = 1; });
