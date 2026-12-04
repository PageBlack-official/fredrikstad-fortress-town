// Vær-menyen (SOT LIV 2 steg 7): trykker seg gjennom valgene i telefonformat (iPhone 15 i Safari: 393×695, DPR 3) på én side som
// går hele tida, uten ny lasting. Per valg: bilde av resultatet, glidningen (solhøyde + middellyshet i små bilder hvert ~120 ms, så
// hopp synes), aria-checked og merket, og F2 (3D-pass i 3 s ro etter at glidningen er ferdig). Til slutt «Været nå» (nullstiller).
// Bruk: PW_GPU=1 node verktoy/liv2_meny.mjs <index.html> <ut-mappe>   (EKSTRA=&… legges på lenka; standard ?skip=1&vaer=sol&liv=2&hoyde=20)
import { chromium } from './pw.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [,, fil, ut] = process.argv;
if (!fil || !ut) { console.error('bruk: node verktoy/liv2_meny.mjs <index.html> <ut-mappe>'); process.exit(1); }
const html = fs.readFileSync(path.resolve(fil));
const server = http.createServer((q, r) => { r.setHeader('content-type', 'text/html; charset=utf-8'); r.end(html); });
await new Promise(r => server.listen(0, '127.0.0.1', r)); const port = server.address().port;
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
fs.mkdirSync(path.join(ut, 'glid'), { recursive: true });
const W = 393, H = 695, sov = ms => new Promise(r => setTimeout(r, ms));
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
const page = await ctx.newPage(); const feil = []; page.on('pageerror', e => feil.push(e.message)); page.on('console', m => { if (m.type() === 'error') feil.push(m.text().slice(0, 160)); });
await page.goto(`http://127.0.0.1:${port}/index.html?skip=1&vaer=sol&liv=2&hoyde=20${process.env.EKSTRA || ''}`);
await page.waitForFunction(() => window.__klar && window.__klar() && window.__vaareBilder > 5, null, { timeout: 180000, polling: 200 });
await sov(3000);
await page.addStyleTag({ content: '#hint,#kort,#raskmerke{display:none!important}' });
const cdp = await ctx.newCDPSession(page);
const bilde = async (navn) => { const { data } = await cdp.send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(ut, navn + '.png'), Buffer.from(data, 'base64')); };
const smaa = async () => (await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 70, clip: { x: 0, y: 0, width: W, height: H, scale: 0.15 } })).data;
const tilstand = () => page.evaluate(() => ({ valgt: window.__vaer().valgt, sol: window.__vaer().sol, natt: +window.__vaer().natt.toFixed(3), solgang: window.__solgang(),
  skyer: window.__liv ? { paa: window.__liv().skyer.paa, mal: window.__liv().skyer.mal } : null,
  merke: document.getElementById('vaer').getAttribute('aria-label'), merkeTekst: document.getElementById('vaer').textContent,
  checked: [...document.querySelectorAll('#vaervalg [data-v]')].filter(b => b.getAttribute('aria-checked') === 'true').map(b => b.dataset.v) }));
const res = { lenke: page.url(), valg: [] };

// den åpne menyen
await page.click('#vaer'); await sov(500);
res.meny = await page.evaluate(() => { const r = document.getElementById('vaervalg').getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height, bunn: r.bottom, knapper: [...document.querySelectorAll('#vaervalg [data-v]')].map(b => b.textContent) }; });
await bilde('meny-aapen');
await page.click('#vaer'); await sov(400);

for (const k of (process.env.VALG || 'opp,ned,skyer,dag,naa').split(',')) {
  await page.click('#vaer'); await sov(350);
  const p0 = await page.evaluate(() => window.__pt.pass3d);
  await page.click(`#vaervalg [data-v="${k}"]`);
  const t0 = Date.now(), spor = [];
  while (Date.now() - t0 < 5200) {
    const d = await smaa(); const s = await page.evaluate(() => window.__solgang());
    const n = spor.length; fs.writeFileSync(path.join(ut, 'glid', `${k}-${String(n).padStart(3, '0')}.jpg`), Buffer.from(d, 'base64'));
    spor.push({ ms: Date.now() - t0, h: s.h, gyllen: s.gyllen, himmel: s.himmel, glir: undefined });
  }
  await sov(1800);
  const p1 = await page.evaluate(() => window.__pt.pass3d);
  // F2: 3 s i ro etter glidningen
  const ro = await page.evaluate(() => new Promise(ok => { const a = window.__pt.pass3d; setTimeout(() => ok(window.__pt.pass3d - a), 3000); }));
  const st = await tilstand(); await bilde('valg-' + k);
  res.valg.push({ k, pass3dUnderGlid: p1 - p0, pass3dIRo3s: ro, ...st, spor });
  console.log(k, JSON.stringify({ ro, glid: p1 - p0, valgt: st.valgt, sol: st.sol, checked: st.checked, merke: st.merke, h: st.solgang.h, g: st.solgang.gyllen, skyer: st.skyer }));
}
res.feil = feil;
fs.writeFileSync(path.join(ut, 'meny.json'), JSON.stringify(res, null, 1));
console.log('meny', JSON.stringify(res.meny), feil.length ? 'FEIL ' + JSON.stringify(feil) : 'ingen feil');
await browser.close(); server.close();
