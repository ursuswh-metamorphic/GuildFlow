import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve('docs/design/exploration');
http.createServer((req,res)=>{
  const url=new URL(req.url,'http://127.0.0.1');
  const file=path.resolve(root,'.'+decodeURIComponent(url.pathname==='/'?'/index.html':url.pathname));
  if(!file.startsWith(root+path.sep)){res.writeHead(403).end();return;}
  if(!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404).end();return;}
  res.setHeader('Content-Type',({'html':'text/html; charset=utf-8','js':'text/javascript; charset=utf-8','css':'text/css; charset=utf-8'})[path.extname(file).slice(1)]||'application/octet-stream');
  res.setHeader('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'");
  res.setHeader('X-Content-Type-Options','nosniff');res.end(fs.readFileSync(file));
}).listen(4173,'127.0.0.1',()=>console.log('Design exploration: http://127.0.0.1:4173 (synthetic, local only)'));
