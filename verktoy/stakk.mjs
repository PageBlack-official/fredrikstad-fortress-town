// Tar stakken fra Chromium når kartet henger under lasting (PAG-1769). Bruk: node verktoy/stakk.mjs ut/enkel/index.html [ms før pause]
import { chromium } from './pw.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const file=process.argv[2]; const dir=path.dirname(file);
const server=http.createServer((q,r)=>{ const p=path.join(dir, q.url.split('?')[0]==='/'?'index.html':q.url.split('?')[0]); if(fs.existsSync(p)&&fs.statSync(p).isFile()){ r.end(fs.readFileSync(p)); } else { r.statusCode=404; r.end(); } });
await new Promise(r=>server.listen(0,'127.0.0.1',r)); const port=server.address().port;
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const page=await browser.newPage();
const cdp=await page.context().newCDPSession(page);
await cdp.send('Debugger.enable');
cdp.on('Debugger.paused', async ev=>{ for(const f of ev.callFrames.slice(0,12)) console.log(f.functionName||'(anon)', 'linje', f.location.lineNumber+1, 'kol', f.location.columnNumber);
  // lokale variabler i topp-rammen
  for(const sc of ev.callFrames[0].scopeChain.slice(0,1)){ const p=await cdp.send('Runtime.getProperties',{objectId:sc.object.objectId}); console.log(p.result.slice(0,30).map(x=>x.name+'='+(x.value?.description||x.value?.value)).join(' | ')); }
  process.exit(0); });
page.goto(`http://127.0.0.1:${port}/index.html?skip=1`).catch(()=>{});
await new Promise(r=>setTimeout(r, +(process.argv[3]||20000)));
console.log('pauser…'); await cdp.send('Debugger.pause');
await new Promise(r=>setTimeout(r,15000)); console.log('ingen pause'); process.exit(1);
