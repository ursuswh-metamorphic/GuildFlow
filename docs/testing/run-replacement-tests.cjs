// Fixed local PostgreSQL target; pytest creates/removes only its random schemas.
const {spawnSync} = require("node:child_process");
const fs = require("node:fs"), path = require("node:path");
const build = process.argv.slice(2).find(arg=>arg!=="--full") || path.join(process.env.LOCALAPPDATA,"Temp/GuildFlow-phase0-20261129");
const full = process.argv.includes("--full");
const result = spawnSync(path.join(build,"backend/.venv/Scripts/python.exe"), ["-m","pytest",...(full?[]:["tests/test_settlement_api.py","tests/test_transaction_replacement.py"]),"-q"], {
  cwd: full?path.join(build,"backend"):"backend", encoding:"utf8", timeout:900000,
  env:{...process.env,GUILDFLOW_TEST_DATABASE_URL:"postgresql+psycopg://guildflow:local_only@127.0.0.1:15432/guildflow",...(full?{GUILDFLOW_RUN_CHAIN_E2E:"1",GUILDFLOW_MAILPIT_HTTP_PORT:"28025"}:{})},
});
const output = (result.stdout||"")+(result.stderr||"");
fs.writeFileSync(`docs/testing/replacement-${full?"full-":""}python.txt`,output);
console.log(output.slice(-5000));
if(result.error || result.status!==0)process.exitCode=1;
