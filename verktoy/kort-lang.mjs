// Kontrollbilder av huskortet med lang tekst (SOT INNHOLD 1, 07.12): «kort» og «full» på smal skjerm, toppen og bunnen i sidepanelet.
// Bruk: PW_GPU=1 node verktoy/kort-lang.mjs <index.html> <utmappe> [hus-id] [skjerm ...]
// Tilfeller: «ekte» (husets egen tekst), «p2500» (prøvetekst på 2500 tegn, bare i nettleseren, aldri i data) og «s12» (12 steder i lista).
// Skjermer: m393 (393×852, tetthet 3, iPhone), s451 (451×840), l852 (852×393 liggende mobil), d1440 (1440×900).
// Skriver <utmappe>/<skjerm>-<tilfelle>-<tilstand>.png og maal.json (kortets høyde, skjermhøyden, om «Les mer» vises, rullehøyden).
import { chromium } from './pw.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [,, file, ut, hus = 'bnr-193870279', ...bare] = process.argv;
if (!file || !ut) { console.error('bruk: node verktoy/kort-lang.mjs <index.html> <utmappe> [hus-id] [skjerm ...]'); process.exit(1); }
fs.mkdirSync(ut, { recursive: true }); const dir = path.dirname(file);
const server = http.createServer((q, r) => { const u = q.url.split('?')[0].split('#')[0]; const p = path.join(dir, u === '/' ? path.basename(file) : u); if (fs.existsSync(p) && fs.statSync(p).isFile()) { r.setHeader('content-type', p.endsWith('.html') ? 'text/html; charset=utf-8' : 'application/octet-stream'); r.end(fs.readFileSync(p)); } else { r.statusCode = 404; r.end(); } });
await new Promise(r => server.listen(0, '127.0.0.1', r)); const port = server.address().port;
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1';
const SKJERM = { m393: { viewport: { width: 393, height: 852 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, userAgent: IPHONE },
  s451: { viewport: { width: 451, height: 840 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
  l852: { viewport: { width: 852, height: 393 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, userAgent: IPHONE },
  d1440: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 } };
// prøveteksten: 2500 tegn klarspråk, laget her og bare satt inn i nettleseren
const SETN = ['Huset står i en av de eldste gatene i festningsbyen.', 'Bygget har vært bolig, verksted og butikk.', 'Fasaden mot gata er pusset og malt.', 'Taket er tekket med rød tegl.', 'Bak huset ligger en liten gårdsplass.'];
let P = ''; for (let i = 0; P.length < 2500; i++) P += (P ? ' ' : '') + SETN[i % SETN.length];
P = P.slice(0, 2500);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const maal = [];
for (const [navn, opt] of Object.entries(SKJERM).filter(([n]) => !bare.length || bare.includes(n))) {
  const ctx = await browser.newContext(opt); const page = await ctx.newPage(); const feil = []; page.on('pageerror', e => feil.push(e.message));
  await page.goto(`http://127.0.0.1:${port}/${path.basename(file)}?skip=1#hus=${hus}`);
  await page.waitForFunction(() => document.getElementById('kort')?.classList.contains('vis'), null, { timeout: 120000 });
  await page.waitForTimeout(2500);
  const ekte = await page.evaluate(() => { const k = document.getElementById('kort'); return { hist: k.querySelector('.hist').textContent, b: k.querySelector('.b').textContent, her: k.querySelector('.her').innerHTML }; });
  for (const tilf of ['ekte', 'p2500', 's12']) {
    await page.evaluate(([tilf, P, e]) => {
      const k = document.getElementById('kort'); const mer = k.querySelector('.mer');
      if (mer.getAttribute('aria-expanded') === 'true') mer.click();
      k.querySelector('.hist').textContent = tilf === 'p2500' ? P : e.hist;
      k.querySelector('.her').innerHTML = tilf === 's12' ? Array.from({ length: 12 }, (_, i) => `<li>Sted nummer ${i + 1} i bygget</li>`).join('') : e.her;
      k.querySelector('.rull').scrollTop = 0;
    }, [tilf, P, ekte]);
    await page.waitForTimeout(900);
    const les = async tilst => { const m = await page.evaluate(() => { const k = document.getElementById('kort'), r = k.querySelector('.rull'), b = k.getBoundingClientRect(), mer = k.querySelector('.mer');
      return { topp: Math.round(b.top), bunn: Math.round(b.bottom), hoyde: Math.round(b.height), vh: innerHeight, mer: mer.hidden ? null : mer.textContent.trim(), rull: [Math.round(r.scrollTop), r.clientHeight, r.scrollHeight], klipp: r.classList.contains('klipp') }; });
      maal.push({ skjerm: navn, tilfelle: tilf, tilstand: tilst, ...m }); await page.screenshot({ path: path.join(ut, `${navn}-${tilf}-${tilst}.png`) }); };
    await les('kort');
    const smal = await page.evaluate(() => !matchMedia('(min-width: 720px)').matches);
    if (smal && await page.evaluate(() => !document.querySelector('#kort .mer').hidden)) {
      await page.click('#kort .mer'); await page.waitForTimeout(900); await les('full');
      await page.evaluate(() => { const r = document.querySelector('#kort .rull'); r.scrollTop = r.scrollHeight; }); await page.waitForTimeout(400); await les('full-bunn');
    } else if (!smal) {
      await page.evaluate(() => { const r = document.querySelector('#kort .rull'); r.scrollTop = r.scrollHeight; }); await page.waitForTimeout(400); await les('bunn');
    }
  }
  if (feil.length) console.log(navn, 'FEIL', JSON.stringify(feil));
  await ctx.close();
}
fs.writeFileSync(path.join(ut, 'maal.json'), JSON.stringify(maal, null, 1));
for (const m of maal) console.log(m.skjerm, m.tilfelle, m.tilstand, `kort ${m.topp}–${m.bunn} (h ${m.hoyde}) av ${m.vh}`, m.mer || '-', 'rull', m.rull.join('/'), m.klipp ? 'uttoning' : '');
await browser.close(); server.close();
