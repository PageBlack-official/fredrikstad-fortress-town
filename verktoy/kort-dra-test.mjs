// Dra-test for huskortets to høyder (SOT INNHOLD 1, 07.12): grepet opp = «full», ned = «kort», rulling i «full» flytter ikke kortet,
// og kameraet (window.__kam) står stille gjennom alt. Bruk: PW_GPU=1 node verktoy/kort-dra-test.mjs <index.html> [hus-id]
import { chromium } from './pw.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [,, file, hus = 'bnr-193870279'] = process.argv; const dir = path.dirname(file);
const server = http.createServer((q, r) => { const u = q.url.split('?')[0]; const p = path.join(dir, u === '/' ? path.basename(file) : u); if (fs.existsSync(p) && fs.statSync(p).isFile()) { r.setHeader('content-type', 'text/html; charset=utf-8'); r.end(fs.readFileSync(p)); } else { r.statusCode = 404; r.end(); } });
await new Promise(r => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const ctx = await browser.newContext({ viewport: { width: 393, height: 852 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const page = await ctx.newPage(); const feil = []; page.on('pageerror', e => feil.push(e.message)); const cdp = await ctx.newCDPSession(page);
await page.goto(`http://127.0.0.1:${server.address().port}/${path.basename(file)}?skip=1#hus=${hus}`);
await page.waitForFunction(() => document.getElementById('kort')?.classList.contains('vis'), null, { timeout: 120000 }); await page.waitForTimeout(2500);
await page.evaluate(() => { document.querySelector('#kort .hist').textContent = 'Prøvetekst i nettleseren, aldri i data. '.repeat(60); }); await page.waitForTimeout(500);   // lang nok til å rulle i «full»
const tilst = () => page.evaluate(() => { const k = document.getElementById('kort'), c = window.__kam(); return { full: k.classList.contains('full'), apen: k.classList.contains('vis'), topp: Math.round(k.getBoundingClientRect().top), rull: k.querySelector('.rull').scrollTop, kam: [c.x.toFixed(2), c.z.toFixed(2), c.zoom.toFixed(3)].join(',') }; });
async function dra(x, y0, y1, n = 8){ await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y: y0 }] });
  for (let i = 1; i <= n; i++){ await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x, y: y0 + (y1 - y0) * i / n }] }); await page.waitForTimeout(16); }
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await page.waitForTimeout(800); }
const ut = []; const logg = async n => { const t = await tilst(); ut.push(t); console.log(n.padEnd(28), JSON.stringify(t)); return t; };
const t0 = await logg('start');
const grep = async () => page.evaluate(() => { const r = document.querySelector('#kort h2').getBoundingClientRect(); return [r.left + 40, r.top + 8]; });
let [gx, gy] = await grep(); await dra(gx, gy, gy - 180); const t1 = await logg('grep opp');
const r = await page.evaluate(() => { const r = document.querySelector('#kort .rull').getBoundingClientRect(); return [r.left + 60, r.top + r.height * 0.7]; });
await dra(r[0], r[1], r[1] - 200, 10); const t2 = await logg('fingeren ruller teksten');
[gx, gy] = await grep(); await dra(gx, gy, gy + 150); const t3 = await logg('grep ned');
await page.click('#kort .mer'); await page.waitForTimeout(800); const t4 = await logg('Les mer');
await page.click('#kort .mer'); await page.waitForTimeout(800); const t5 = await logg('Vis mindre');
const ok = !t0.full && t1.full && t2.full && t2.rull > 0 && t2.topp === t1.topp && !t3.full && t3.apen && t4.full && !t5.full && new Set(ut.map(t => t.kam)).size === 1 && !feil.length;
console.log(ok ? 'OK: to høyder, dra og rulling virker, kameraet stod stille' : 'FEIL ' + JSON.stringify(feil));
await browser.close(); server.close(); process.exit(ok ? 0 : 1);
