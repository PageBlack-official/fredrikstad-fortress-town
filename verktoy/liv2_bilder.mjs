// Bilder i telefonformat for SOT LIV 2 (solgløtt, lav sol, himmel): én nettleser, mange lenker. Hver linje i listefila er
// «navn  ?spørring» (spørringen legges etter ?skip=1). Telefonprofil som bilde-mobil.mjs (390×844, DPR 3, berøring).
// Bruk: PW_GPU=1 node verktoy/liv2_bilder.mjs <index.html> <liste.txt> <ut-mappe>     (VENT=ms etter at kartet er klart, standard 2500)
import { chromium } from './pw.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [,, fil, liste, ut] = process.argv;
if (!fil || !liste || !ut) { console.error('bruk: node verktoy/liv2_bilder.mjs <index.html> <liste.txt> <ut-mappe>'); process.exit(1); }
const html = fs.readFileSync(path.resolve(fil));
const server = http.createServer((q, r) => { r.setHeader('content-type', 'text/html; charset=utf-8'); r.end(html); });
await new Promise(r => server.listen(0, '127.0.0.1', r)); const port = server.address().port;
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
fs.mkdirSync(ut, { recursive: true });
const linjer = fs.readFileSync(liste, 'utf8').split('\n').map(l => l.trim()).filter(l => l && !l.startsWith('#'));
const W = +(process.env.W || 390), H = +(process.env.H || 844), DPR = +(process.env.DPR || 3);
for (const l of linjer) {
  const [navn, q = ''] = l.split(/\s+/);
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DPR, isMobile: true, hasTouch: true });
  const page = await ctx.newPage(); const feil = []; page.on('pageerror', e => feil.push(e.message)); page.on('console', m => { if (m.type() === 'error') feil.push(m.text().slice(0, 160)); });
  await page.goto(`http://127.0.0.1:${port}/index.html?skip=1${q}`);
  try { await page.waitForFunction(() => window.__klar && window.__klar() && window.__vaareBilder > 5, null, { timeout: 120000, polling: 200 }); } catch (e) { feil.push('ikke klar'); }
  await page.waitForTimeout(+(process.env.VENT || 2500));
  await page.addStyleTag({ content: '#hint,#kort,#raskmerke{display:none!important}' });
  const info = await page.evaluate(() => ({ sol: window.__solgang ? window.__solgang() : null, liv: window.__liv ? window.__liv().skyer : null }));
  const cdp = await ctx.newCDPSession(page); const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(path.join(ut, navn + '.png'), Buffer.from(data, 'base64'));
  console.log(navn, JSON.stringify(info), feil.length ? 'FEIL ' + JSON.stringify(feil) : '');
  await ctx.close();
}
await browser.close(); server.close();
