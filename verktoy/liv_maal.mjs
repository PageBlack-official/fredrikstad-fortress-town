// Livmåler (SOT LIV 1, 19.11): måler F2 og F3 for det frosne bybildet med livlag (src/01 post.frys/renderLiv, src/15_loop bareLiv).
//   F2a  i ro i hjemmevisningen (vann i bildet) i 3 s: hvor mange ganger kjøres 3D-passet (window.__pt.pass3d) og hvor mange livbilder.
//   F2b  hva koster et livbilde mot et fullt bilde på samme maskin: window.__maal='les' (én piksel leses etter hvert pass, så tida tar
//        med det GPU-en har igjen; gl.finish venter ikke på ANGLE/Metal, LESMEG 13.11). Kartet tvinges til å tegne hvert rAF i 4 s,
//        én gang med livbilder (window.__livTving) og én gang med fulle bilder (map.triggerRepaint), samme side, samme kamera.
//        Nettleseren startes uten vsync-tak, så bildene per sekund er det maskinen klarer, ikke 60.
//   F3   samme bilde: fast vanntid (?t=5), skjermbilde av livbildet (frys) og av et fullt bilde (?frys=0), hjem + nær. Livets egne
//        piksler finnes som forskjellen mellom to fulle bilder med ulik vanntid (?t=5 mot ?t=6). Avviket regnes i liv_bilde.py.
// Bruk: PW_GPU=1 node verktoy/liv_maal.mjs <index.html> <ut-mappe>     (miljø: PROFIL=maskin|telefon|begge, RUNDER=2, EKSTRA=&…)
import { chromium } from './pw.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [,, fil, ut] = process.argv;
if (!fil || !ut) { console.error('bruk: node verktoy/liv_maal.mjs <index.html> <ut-mappe>'); process.exit(1); }
const RUNDER = +(process.env.RUNDER || 2), EKSTRA = process.env.EKSTRA || '';
const PROFILER = { maskin: { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 2 },
  telefon: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true } };
const valgt = (process.env.PROFIL || 'begge') === 'begge' ? Object.keys(PROFILER) : [process.env.PROFIL];
const html = fs.readFileSync(path.resolve(fil));
const server = http.createServer((q, r) => { r.setHeader('content-type', 'text/html; charset=utf-8'); r.end(html); });
await new Promise(r => server.listen(0, '127.0.0.1', r)); const port = server.address().port;
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
fs.mkdirSync(ut, { recursive: true });
const med = a => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return s[Math.floor(s.length / 2)]; };
const sov = ms => new Promise(r => setTimeout(r, ms));
async function side(prof, q) {
  const ctx = await browser.newContext(PROFILER[prof]); const page = await ctx.newPage(); const feil = []; page.on('pageerror', e => feil.push(e.message));
  await page.goto(`http://127.0.0.1:${port}/index.html?skip=1&vaer=sol${q}${EKSTRA}`);
  await page.waitForFunction(() => window.__klar && window.__klar() && window.__vaareBilder > 5, null, { timeout: 180000, polling: 200 });
  return { ctx, page, feil };
}
async function stilleTil(page, az, zoom, tx, ty) { await page.evaluate(a => window.__vis(...a), [az, zoom, tx, ty]);
  for (let i = 0; i < 60; i++) { await sov(200); if (!(await page.evaluate(() => map.isMoving()))) break; } await sov(1500); }
const res = { profiler: valgt, runder: RUNDER, f2a: {}, f2b: {}, f3: {} };

// F2a + F2b
for (const prof of valgt) for (let r = 0; r < RUNDER; r++) for (const v of [{ navn: 'frys', q: '' }, { navn: 'uten', q: '&frys=0' }]) {
  const { ctx, page, feil } = await side(prof, v.q);
  await stilleTil(page, 200, 1.3, 25, 25);
  const a = await page.evaluate(() => new Promise(ok => { const f0 = window.__frys(), p0 = window.__pt.pass3d, k0 = window.__kartBilder, vann = window.__flytInfo().vann;
    setTimeout(() => { const f1 = window.__frys(); ok({ vann, sek: 3, kartBilder: window.__kartBilder - k0, pass3d: window.__pt.pass3d - p0, livBilder: f1.livBilder - f0.livBilder, frosset: f1.frosset, fi: f1, kallLiv: window.__pt.liv ? window.__pt.kall : null }); }, 3000); }));
  (res.f2a[`${prof}/${v.navn}`] ||= []).push(a);
  // F2b: tvunget hvert rAF, med __maal='les'
  const b = {};
  for (const modus of (v.navn === 'frys' ? ['liv', 'full'] : ['full'])) {
    b[modus] = await page.evaluate(m => new Promise(ok => { window.__maal = 'les'; window.__logg = []; const kl = []; const h = () => kl.push(performance.now()); map.on('render', h);
      let paa = true; if (m === 'liv') window.__livTving = true; const loop = () => { if (!paa) return; if (m === 'full') map.triggerRepaint(); requestAnimationFrame(loop); }; loop();
      setTimeout(() => { paa = false; window.__livTving = false; map.off('render', h); const L = window.__logg; window.__logg = null; window.__maal = false;
        ok({ kl, r: L.map(x => x.r), liv: L.filter(x => x.l).length, n: L.length, kall: L.map(x => x.kall), s: L.map(x => x.s), b: L.map(x => x.b) }); }, 4000); }), modus);
    await sov(500); }
  const o = {}; for (const [k, d] of Object.entries(b)) { const iv = []; for (let i = 1; i < d.kl.length; i++) iv.push(d.kl[i] - d.kl[i - 1]);
    o[k] = { bilder_s: +(d.kl.length / 4).toFixed(1), mellom_ms: +med(iv).toFixed(2), ramme_ms: +med(d.r).toFixed(2), pass3d_ms: +med(d.s).toFixed(2), blekk_ms: +med(d.b).toFixed(2), kall: med(d.kall), andelLiv: +(d.liv / Math.max(1, d.n)).toFixed(2) }; }
  if (o.liv && o.full) o.forhold = +(o.liv.ramme_ms / o.full.ramme_ms).toFixed(3);
  (res.f2b[`${prof}/${v.navn}`] ||= []).push(o);
  console.log(`${prof} r${r + 1} ${v.navn}: ro ${JSON.stringify(a)} | ${JSON.stringify(o)}${feil.length ? ' FEIL ' + feil[0] : ''}`);
  await ctx.close();
}

// F3: skjermbilder med fast vanntid
const STED = [['hjem', 200, 1.3, 25, 25], ['naer', 200, 4, 40, 40]];
if (!process.env.UTEN_F3) for (const prof of valgt) for (const v of [{ navn: 'frys-t5', q: '&t=5' }, { navn: 'full-t5', q: '&t=5&frys=0' }, { navn: 'full-t6', q: '&t=6&frys=0' }]) {
  const { ctx, page } = await side(prof, v.q);
  for (const [sted, az, z, tx, ty] of STED) {
    await stilleTil(page, az, z, tx, ty);
    const f0 = await page.evaluate(() => window.__frys().liv); await sov(600);
    const info = await page.evaluate(() => ({ ...window.__frys(), sisteLiv: window.__pt.liv }));
    await page.screenshot({ path: path.join(ut, `${prof}-${sted}-${v.navn}.png`) });
    (res.f3[`${prof}/${sted}`] ||= {})[v.navn] = { livFor: f0, ...info };
  }
  await ctx.close(); console.log('F3', prof, v.navn);
}
fs.writeFileSync(path.join(ut, 'liv_maal.json'), JSON.stringify(res, null, 1));
await browser.close(); server.close();
