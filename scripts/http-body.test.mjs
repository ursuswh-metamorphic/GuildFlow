import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import ts from 'typescript';
const exports={};
vm.runInNewContext(ts.transpileModule(fs.readFileSync('apps/web/lib/http-body.ts','utf8'),{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.CommonJS}}).outputText,{exports,Uint8Array});
const request=(chunks,length)=>({headers:new Headers(length===undefined?{}:{'content-length':length}),body:new ReadableStream({start(controller){for(const c of chunks)controller.enqueue(c);controller.close();}})});
test('proxy accepts exact 256 KiB and preserves bytes',async()=>{
 const bytes=new Uint8Array(262144).fill(77);
 assert.deepEqual(new Uint8Array(await exports.boundedBody(request([bytes],'262144'))),bytes);
});
test('proxy rejects advertised excess before reading body',async()=>{
 let read=false;
 await assert.rejects(exports.boundedBody({headers:new Headers({'content-length':'262145'}),get body(){read=true;throw Error('must not read');}}),exports.PayloadTooLarge);
 assert.equal(read,false);
});
test('proxy rejects chunked and falsely short bodies exceeding quota',async()=>{
 for(const length of [undefined,'1'])await assert.rejects(exports.boundedBody(request([new Uint8Array(262144),new Uint8Array(1)],length)),exports.PayloadTooLarge);
});
