// Kontrollbilder av en kategori i «Finn» (PAG-2105, spøkelsesikonet): ikonraden, trefflista og nålene i kartet, smal og bred skjerm.
// Bruk: PW_GPU=1 node verktoy/ikon-bilder.mjs <index.html> <utmappe> [kategori] [variant=svg-innhold ...]
// Varianter: «navn=<svg-innhold>» byttes inn i nettleseren (ikonraden, lista og nålene) for kategorien, så tre tegninger kan ses side om side
// uten å bygge på nytt. Uten varianter tas bare det som står i bygget («bygd»).
import { chromium } from './pw.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [,, file, ut, kat = 'spokelse', ...v] = process.argv; const dir = path.dirname(file); fs.mkdirSync(ut, { recursive: true });
const varianter = v.length ? v.map(x => [x.slice(0, x.indexOf('=')), x.slice(x.indexOf('=') + 1)]) : [['bygd', null]];
const server = http.createServer((q, r) => { const u = q.url.split('?')[0]; const p = path.join(dir, u === '/' ? path.basename(file) : u); if (fs.existsSync(p) && fs.statSync(p).isFile()) { r.setHeader('content-type', 'text/html; charset=utf-8'); r.end(fs.readFileSync(p)); } else { r.statusCode = 404; r.end(); } });
await new Promise(r => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (const [skjerm, opt] of [['smal', { viewport: { width: 393, height: 852 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true }], ['bred', { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 }]]) {
  const ctx = await browser.newContext(opt); const page = await ctx.newPage(); const feil = []; page.on('pageerror', e => feil.push(e.message));
  await page.goto(`http://127.0.0.1:${server.address().port}/${path.basename(file)}?skip=1`);
  await page.waitForFunction(() => window.__sok && window.__kam && !window.__kam().intro, null, { timeout: 120000 }); await page.waitForTimeout(2000);
  for (const [navn, svg] of varianter) {
    const bytt = () => page.evaluate(([k, svg]) => { if (!svg) return; document.querySelectorAll(`[data-k="${k}"] .merke svg, .naal[data-kat="${k}"] .merke svg`).forEach(s => { s.innerHTML = svg; }); }, [kat, svg]);
    await page.evaluate(() => { const p = document.getElementById('sokpanel'); if (p.hidden) document.getElementById('sok').click(); });
    await page.waitForTimeout(500);
    await page.evaluate(k => { const b = document.querySelector(`#sokpanel [data-k="${k}"]`); if (b.getAttribute('aria-pressed') !== 'true') b.click(); }, kat);
    await page.waitForTimeout(1200); await bytt();
    await page.screenshot({ path: path.join(ut, `${skjerm}-${navn}-panel.png`) });
    await page.evaluate(() => document.querySelector('#sokpanel .lukk').click()); await page.waitForTimeout(400);
    const n = await page.evaluate(k => window.__sok.kategori(k), kat); await page.waitForTimeout(800); await bytt();
    await page.screenshot({ path: path.join(ut, `${skjerm}-${navn}-naaler.png`) });
    // valgt sted: kameraet glir dit, kortet åpnes (nåla blir stor)
    await page.evaluate(k => { const e = document.querySelector(`.naal[data-kat="${k}"]`); if (e) e.click(); }, kat); await page.waitForTimeout(2200); await bytt();
    await page.screenshot({ path: path.join(ut, `${skjerm}-${navn}-valgt.png`) });
    // nærbilde av den første nåla (rammet inn rundt merket), så tegningen kan leses i virkelig størrelse
    const r = await page.evaluate(k => { const e = document.querySelector(`.naal[data-kat="${k}"] .merke`); if (!e) return null; const b = e.getBoundingClientRect(); const x = Math.max(0, b.x - 30), y = Math.max(0, b.y - 30); return b.width && b.x < innerWidth && b.y < innerHeight ? { x, y, width: Math.min(b.width + 60, innerWidth - x), height: Math.min(b.height + 60, innerHeight - y) } : null; }, kat);
    if (r) await page.screenshot({ path: path.join(ut, `${skjerm}-${navn}-naal-naer.png`), clip: r });
    console.log(skjerm, navn, 'nåler', n, feil.length ? 'FEIL ' + JSON.stringify(feil) : '');
    await page.keyboard.press('Escape'); await page.evaluate(k => window.__sok.kategori(null), kat); await page.waitForTimeout(600);
  }
  await ctx.close();
}
await browser.close(); server.close();
