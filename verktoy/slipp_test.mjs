// Slipp etter dra (Vegar 19.11, iPhone: «når jeg stopper og tar bort fingeren flytter kartet seg litt … ikke konsekvent»).
// En finger som har stoppet, skal gi null flytting; et ekte kast skal gli som før. «Bunke»-sakene etterligner en opptatt telefon:
// berøringene behandles samlet lenge etter at de skjedde, med hendelsenes egne tidsstempler (LESMEG «Slipp på telefon»).
// Samme oppsett som tomler_test.mjs. Bruk: node verktoy/slipp_test.mjs ut/enkel/index.html   (exit 1 ved feil)
import { chromium } from './pw.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const file=process.argv[2]; const dir=path.dirname(file);
const server=http.createServer((q,r)=>{ r.setHeader('content-type','text/html; charset=utf-8'); r.end(fs.readFileSync(path.join(dir,'index.html'))); });
await new Promise(r=>server.listen(0,'127.0.0.1',r)); const port=server.address().port;
const browser=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await browser.newContext({viewport:{width:393,height:723}, hasTouch:true, isMobile:true}); const page=await ctx.newPage();
await page.goto(`http://127.0.0.1:${port}/index.html?skip=1`,{waitUntil:'load'});
await page.waitForFunction(()=>window.__klar && window.__klar(), null, {timeout:120000}); await page.waitForTimeout(3000);
// [ms siden forrige, x i px] per berøring
const DRA=Array.from({length:10},(_,i)=>[10,(i+1)*1.5]);                                   // 150 px/s i 100 ms
const BREMS=(()=>{ const p=[...DRA]; let x=15, v=0.15; for(let i=0;i<10;i++){ v=Math.max(0,v-0.015); x+=v*10; p.push([10,+x.toFixed(2)]); } return p; })();   // så 150 -> 0 px/s på 100 ms
const SAKTE=Array.from({length:6},(_,i)=>[20,(i+1)*0.6]);                                  // 30 px/s i 120 ms
const SAKER=[   // navn, berøringer, ms fra siste berøring til løft, bunke, fasit
  ['oppvarming (telles ikke)', DRA, 5, false, null],
  ['kontroll: ekte kast glir', DRA, 5, false, 'kast'],
  ['bremser til stopp, løfter 30 ms etter: ingen glidning', BREMS, 30, false, 'stopp'],
  ['står 80 ms, tommelen ruller 3 px idet den løfter: ingen glidning', [...DRA,[80,18]], 5, false, 'stopp'],
  ['sakte dra (30 px/s) behandlet i bunke: ingen glidning', SAKTE, 5, true, 'stopp'],
  ['ekte kast behandlet i bunke: glir som et kast', DRA, 5, true, 'kast'],
];
let feil=0;
for(const [navn, pkt, loftEtter, bunke, fasit] of SAKER){
  const r=await page.evaluate(async ([pkt,loftEtter,bunke])=>{
    const el=map.getCanvasContainer(), ref=map.getCenter();
    const vent=ms=>{ const t=performance.now(); while(performance.now()-t<ms); };
    const T=x=>new Touch({identifier:0, target:el, clientX:120+x, clientY:420});
    const send=(type,touches,tid)=>{ const ev=new TouchEvent(type,{touches, targetTouches:touches, changedTouches:touches, bubbles:true, cancelable:true});
      if(tid!==undefined) Object.defineProperty(ev,'timeStamp',{value:tid}); el.dispatchEvent(ev); };
    send('touchstart',[T(0)]); let loft;
    if(!bunke){ for(const [dt,x] of pkt){ vent(dt); send('touchmove',[T(x)]); } vent(loftEtter); send('touchend',[]); loft=performance.now(); }
    else { let t=performance.now(); const plan=pkt.map(([dt,x])=>[t+=dt,x]); loft=t+loftEtter; vent(loft-performance.now()+2);
      for(const [tid,x] of plan) send('touchmove',[T(x)],tid); send('touchend',[],loft); }
    map.jumpTo({center:ref}); const p0=map.project(ref);
    vent(120);   // en treg telefon behandler slippet lenge etter at fingeren løftet
    map.easeTo({center:map.getCenter(), noMoveStart:true, freezeElevation:true, duration:500}, {originalEvent:{type:'touchend', timeStamp:loft}});
    await new Promise(r=>setTimeout(r,12000)); const p1=map.project(ref);
    return {dx:p1.x-p0.x, dy:p1.y-p0.y, logg:(window.__SLIPP?window.__SLIPP.rader:[]).slice(0,3)};
  }, [pkt,loftEtter,bunke]);
  const hopp=Math.hypot(r.dx,r.dy), legit=150*0.26;   // ekte fart × tau (BEV.treghet)
  const ok = fasit==='stopp' ? hopp<3 : hopp>legit*0.5 && hopp<legit*2;
  if(!ok && fasit) feil++;
  console.log(`${ok?'OK  ':'FEIL'} ${navn}: kartet gled ${hopp.toFixed(1)} px etter slipp; ${fasit==='stopp'?'skal stå':'ekte fart gir ca. '+legit.toFixed(0)+' px'}\n       ${r.logg.join(' | ')}`);
}
await browser.close(); server.close(); process.exit(feil?1:0);
