const { spawnSync } = require("node:child_process");
const fs = require("node:fs"), path = require("node:path");
const full = process.argv.includes("--full");
const staged = process.argv.includes("--stage");
if (full && staged && fs.existsSync("docs/testing/phase4-full-python.txt") && !fs.existsSync("docs/testing/phase4-full-first-failure.txt")) {
  fs.copyFileSync("docs/testing/phase4-full-python.txt", "docs/testing/phase4-full-first-failure.txt");
}
else if(full && staged && fs.existsSync("docs/testing/phase4-full-python.txt") && !fs.existsSync("docs/testing/phase4-full-stage-failure.txt")) {
  fs.copyFileSync("docs/testing/phase4-full-python.txt", "docs/testing/phase4-full-stage-failure.txt");
}
const python = process.env.GUILDFLOW_PYTHON || path.join(process.env.LOCALAPPDATA, "Temp/GuildFlow-phase4-20261209/venv/Scripts/python.exe");
const result = spawnSync(python, ["-m", "pytest", ...(full ? [] : ["tests/test_intelligence.py", "tests/test_github_evidence.py::test_intelligence_reuses_proof_metadata_after_disconnect_without_private_bytes"]), "-q"], {
  cwd: staged ? path.join(process.env.LOCALAPPDATA, "Temp/GuildFlow-phase4-20261209/node/backend") : path.resolve("backend"), encoding: "utf8", timeout: 900000,
  env: { ...process.env,
    ...(process.argv.includes("--isolated-chain") ? {GUILDFLOW_TEST_RPC_URL:process.env.GUILDFLOW_TEST_RPC_URL||"http://127.0.0.1:8547"} : {}),
    GUILDFLOW_TEST_DATABASE_URL: "postgresql+psycopg://guildflow:local_only@127.0.0.1:15432/guildflow",
    ...(full ? { GUILDFLOW_RUN_CHAIN_E2E: "1", GUILDFLOW_MAILPIT_HTTP_PORT: "28025" } : {}),
  },
});
const output = (result.stdout || "") + (result.stderr || "");
fs.writeFileSync(`docs/testing/phase4-${full ? "full-" : ""}python.txt`, output);
console.log(output.slice(-7000));
if (result.error || result.status !== 0) process.exitCode = 1;
