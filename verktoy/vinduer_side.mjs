// PAG-1831: v39 | ny med samme kamera. Kameraet tas fra den nye bygget etter __sok.velgSted(navn) (samme inngang som sok-bilder.mjs),
// og legges likt på begge byggene med map.jumpTo. Bruk: PW_GPU=1 node verktoy/vinduer_side.mjs <v39.html> <ny.html> <utprefiks> navn…
import { chromium } from './pw.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [,, v39, ny, ut, ...navn] = process.argv;
const filer = [v39, ny];
const server = http.createServer((q, r) => { const u = q.url.split('?')[0].split('/'); const f = filer[+u[1]]; const p = u.length > 3 || u[2] !== 'index.html' ? path.join(path.dirname(f), u.slice(2).join('/')) : f; if (fs.existsSync(p) && fs.statSync(p).isFile()) { r.end(fs.readFileSync(p)); } else { r.statusCode = 404; r.end(); } });
await new Promise(r => server.listen(0, '127.0.0.1', r)); const port = server.address().port;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const W = 1400, H = 900;
async function side(i){ const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 }); const page = await ctx.newPage();
  const feil = []; page.on('pageerror', e => feil.push(e.message));
  await page.goto(`http://127.0.0.1:${port}/${i}/index.html?skip=1&vaer=sol`); await page.waitForFunction(() => window.__klar && window.__klar() && window.__vaareBilder > 5, null, { timeout: 300000, polling: 200 });
  await page.waitForTimeout(2000); return { page, ctx, feil }; }
const kam = {};
{ const { page, ctx } = await side(1);
  for (const n of navn) { const [nv, pos] = n.split('@');
    if (pos) { const [lng, lat, zoom, pitch, bearing] = pos.split(',').map(Number); kam[n] = { center: { lng, lat }, zoom, pitch, bearing, ok: 'satt' }; continue; }
    const ok = await page.evaluate(n => window.__sok.velgSted(n), nv); await page.waitForTimeout(5000);
    kam[n] = await page.evaluate(() => ({ center: map.getCenter(), zoom: map.getZoom(), pitch: map.getPitch(), bearing: map.getBearing() })); kam[n].ok = ok; }
  await ctx.close(); }
const res = {};
for (const i of [0, 1]) { const { page, ctx, feil } = await side(i);
  for (const n of navn) { await page.evaluate(c => map.jumpTo(c), { center: kam[n].center, zoom: kam[n].zoom, pitch: kam[n].pitch, bearing: kam[n].bearing });
    await page.waitForTimeout(6000); await page.screenshot({ path: `${ut}-${n.split('@')[0]}-${i ? 'ny' : 'v39'}.png` }); }
  res[i ? 'ny' : 'v39'] = feil; await ctx.close(); }
console.log(JSON.stringify({ kam, feil: res })); await b.close(); server.close();
