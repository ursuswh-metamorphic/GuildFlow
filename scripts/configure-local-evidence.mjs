// One local secret, never printed, committed or overwritten. Synthetic development only.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {randomBytes} from 'node:crypto';
const target=fileURLToPath(new URL('../.env.local-evidence',import.meta.url));
try{
  const handle=fs.openSync(target,'wx',0o600);
  try{fs.writeFileSync(handle,'GUILDFLOW_EVIDENCE_ENCRYPTION_KEY='+randomBytes(32).toString('base64')+'\n');}
  finally{fs.closeSync(handle);}
  console.log('Created private local evidence configuration at '+path.basename(target)+'.');
}catch(error){if(error.code!=='EEXIST')throw error;console.log('Kept existing local evidence configuration unchanged.');}
