import { chromium } from './pw.mjs';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const [,, file, punktFil, navn, ...punktArgs] = process.argv;
if (!file || !punktFil || !navn || punktArgs.length === 0) {
  console.error('bruk: node verktoy/treff.mjs <index.html> <standpunkter.json> <navn> <x,y> [<x,y> ...]');
  process.exit(1);
}

const punkter = punktArgs.map((s) => {
  const m = s.match(/^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$/);
  if (!m) {
    console.error(`ugyldig punkt: ${s}`);
    process.exit(1);
  }
  return [Number(m[1]), Number(m[2])];
});

const standpunkter = JSON.parse(fs.readFileSync(punktFil, 'utf8'));
const p = standpunkter.find((item) => item.navn === navn);
if (!p) {
  console.error(`fant ikke standpunkt: ${navn}`);
  process.exit(1);
}

const dir = path.dirname(file);
const W = +(process.env.BREDDE || 1568), H = +(process.env.HOYDE || 765);
const typer = { '.json': 'application/json', '.js': 'text/javascript', '.png': 'image/png', '.html': 'text/html; charset=utf-8' };

const server = http.createServer((q, r) => {
  const u = q.url.split('?')[0];
  const fullPath = path.join(dir, u === '/' ? 'index.html' : u);
  if (fs.existsSync(fullPath) && fs.statSync(fullPath).isFile()) {
    r.setHeader('content-type', typer[path.extname(fullPath)] || 'application/octet-stream');
    r.end(fs.readFileSync(fullPath));
  } else {
    r.statusCode = 404;
    r.end();
  }
});

await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const browser = await chromium.launch({
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
});

try {
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const feil = [];
  page.on('pageerror', (e) => feil.push(e.message));

  await page.goto(`http://127.0.0.1:${port}/${path.basename(file)}?skip=1`, { waitUntil: 'load' });
  await page.waitForFunction(() => typeof window.__gate === 'function', null, { timeout: 60000 });
  await page.waitForTimeout(4000);
  console.error('SIDEFEIL', JSON.stringify(feil).slice(0,600), 'treff:', await page.evaluate(() => typeof window.__treff));
  await page.addStyleTag({ content: '#hjem,#hint,#kort,#lekkasje,.maplibregl-ctrl{display:none!important}' });

  const arg = {
    lat: p.lat,
    lon: p.lon,
    heading: p.heading,
    pitch: Math.min(p.pitch ?? 88.5, 88.5),
    fov: p.fov ?? 75,
    oye: p.oye ?? 2.5,
  };

  if (p.hus && p.z_fot != null) {
    const fot = await page.evaluate((id) => (window.__husFot ? window.__husFot(id) : null), p.hus);
    if (!fot) {
      console.error(`STOPP ${p.navn}: huset ${p.hus} finnes ikke i kartet (z_fot kan ikke regnes)`);
      process.exit(1);
    }
    const f0 = await page.evaluate((a) => window.__gate(a), arg);
    arg.oye = fot.fot + p.z_fot - f0.bakke;
  }

  await page.evaluate((a) => window.__gate(a), arg);

  let forrige = '';
  for (let i = 0; i < 40; i++) {
    await page.waitForTimeout(250);
    const k = await page.evaluate(() => JSON.stringify(window.__gateKamera()));
    if (k === forrige) break;
    forrige = k;
  }
  await page.waitForTimeout(2000);

  for (const [x, y] of punkter) {
    const treff = await page.evaluate(([px, py]) => window.__treffAlt(px, py), [x, y]);
    process.stdout.write(JSON.stringify({ punkt: [x, y], treff }) + '\n');
  }

  const lag = await page.evaluate(() => window.__lag());
  process.stdout.write(JSON.stringify({ lag }) + '\n');

  if (feil.length) console.error('JS-feil:', feil.slice(0, 5).join(' | '));
} finally {
  await browser.close();
  server.close();
}
