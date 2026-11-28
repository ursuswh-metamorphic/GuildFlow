import {test} from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
test('native Foundry failures fail the npm/CI gate',()=>{
  const result=spawnSync(process.execPath,['scripts/foundry.mjs','forge','--guildflow-invalid-flag'],{encoding:'utf8'});
  assert.notEqual(result.status,0);
  assert.match(result.stderr,/unexpected argument|unrecognized|invalid/i);
});
