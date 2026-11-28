// The pinned 1.7.1 npm launcher doesn't forward the native tool's exit status.
// Resolve the official binary using its own platform mapping, and preserve failures for CI.
import fs from 'node:fs';
import path from 'node:path';
import {createRequire} from 'node:module';
import {spawn} from 'node:child_process';
import {fileURLToPath} from 'node:url';
const tool=process.argv[2];
if(!['forge','anvil','cast'].includes(tool)) throw Error('Specify forge, anvil or cast');
const directory=fileURLToPath(new URL(`../node_modules/@foundry-rs/${tool}/`,import.meta.url));
const constants=await import(new URL(`../node_modules/@foundry-rs/${tool}/const.mjs`,import.meta.url));
const binary=constants.BINARY_NAME(tool);
const platformPackage=constants.PLATFORM_SPECIFIC_PACKAGE_NAME(tool);
if(!platformPackage) throw Error('Unsupported Foundry platform');
const require=createRequire(import.meta.url);
let executable;
try {executable=require.resolve(`${platformPackage}/bin/${binary}`);}
catch {executable=path.resolve(directory,'../dist',binary);}
if(!fs.existsSync(executable)) throw Error('Pinned Foundry binary is missing; run npm ci first');
const child=spawn(executable,process.argv.slice(3),{stdio:'inherit'});
child.once('error',()=>{process.exitCode=1;});
const forward=signal=>{if(!child.killed)child.kill(signal);};
const interrupt=()=>forward('SIGINT');const terminate=()=>forward('SIGTERM');
process.on('SIGINT',interrupt);process.on('SIGTERM',terminate);
child.once('exit',(code,signal)=>{
  process.off('SIGINT',interrupt);process.off('SIGTERM',terminate);
  process.exitCode=code??(signal==='SIGINT'?130:1);
});
