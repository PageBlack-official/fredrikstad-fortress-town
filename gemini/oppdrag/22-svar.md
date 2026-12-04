Laget oppdrag/22-krok.py som idempotent injiserer window.__treff og window.__lag i src/15_loop.js etter window.__gateHus og genererer verktoy/treff.mjs basert på verktoy/gatekamera.mjs.
Skriptet bruker samme stråleprojeksjon og kameraventerutine som eksisterende verktøy, og skriver én oppsummeringslinje med tegnantall ved kjøring.Python# FIL: oppdrag/22-krok.py
from pathlib import Path
import re

ANKER = "window.__gateHus="
START_MARK = "// ---- testkrok __treff (01.12) ----"
SLUTT_MARK = "// ---- slutt testkrok ----"

KROK_BLOKK = """// ---- testkrok __treff (01.12) ----
{
  const _treffRay = new THREE.Raycaster();
  _treffRay.layers.enableAll();
  const _treffPtr = new THREE.Vector2();
  const _treffFarge = new THREE.Color();

  const _enkeltUserData = (ud) => {
    if (!ud || typeof ud !== 'object') return {};
    const ut = {};
    for (const [k, v] of Object.entries(ud)) {
      const t = typeof v;
      if (t === 'number' || t === 'string' || t === 'boolean') ut[k] = v;
    }
    return ut;
  };

  const _materialInfo = (obj, face) => {
    const raw = obj.material;
    if (!raw) return null;
    const mat = Array.isArray(raw)
      ? (raw[(face && face.materialIndex != null) ? face.materialIndex : 0] || raw[0] || null)
      : raw;
    if (!mat) return null;
    return {
      type: mat.type || null,
      navn: mat.name || '',
      farge: mat.color && typeof mat.color.getHexString === 'function' ? '#' + mat.color.getHexString() : null,
      transparent: Boolean(mat.transparent),
      opacity: typeof mat.opacity === 'number' ? mat.opacity : 1,
      depthTest: Boolean(mat.depthTest),
      depthWrite: Boolean(mat.depthWrite),
      vertexColors: Boolean(mat.vertexColors),
      har_map: Boolean(mat.map),
      uniforms: mat.uniforms ? Object.keys(mat.uniforms) : [],
    };
  };

  const _vertexFarge = (obj, face) => {
    const geom = obj.geometry;
    if (!geom || !face) return null;
    const col = geom.getAttribute('color');
    if (!col) return null;
    const idx = [face.a, face.b, face.c];
    let r = 0, g = 0, b = 0;
    for (const i of idx) {
      _treffFarge.fromBufferAttribute(col, i);
      r += _treffFarge.r;
      g += _treffFarge.g;
      b += _treffFarge.b;
    }
    return [
      Math.round((r / 3) * 255),
      Math.round((g / 3) * 255),
      Math.round((b / 3) * 255),
    ];
  };

  window.__treff = (x, y) => {
    _treffPtr.set((x / innerWidth) * 2 - 1, -(y / innerHeight) * 2 + 1);
    _treffRay.setFromCamera(_treffPtr, cam);
    scene.updateMatrixWorld(true);
    const hits = _treffRay.intersectObjects(scene.children, true).slice(0, 10);
    return hits.map((h) => {
      const forelder = [];
      let p = h.object.parent;
      while (p) {
        forelder.push(p.name || p.type || '');
        p = p.parent;
      }
      return {
        navn: h.object.name || '',
        type: h.object.type || null,
        forelder,
        avstand: h.distance,
        punkt: [h.point.x, h.point.y, h.point.z],
        modell: [h.point.x, -h.point.z],
        hoyde: h.point.y,
        renderOrder: h.object.renderOrder,
        synlig: Boolean(h.object.visible),
        materiale: _materialInfo(h.object, h.face),
        vertexfarge: _vertexFarge(h.object, h.face),
        uv: h.uv ? [h.uv.x, h.uv.y] : null,
        userData: _enkeltUserData(h.object.userData),
      };
    });
  };

  window.__lag = () => scene.children.map((barn) => {
    let totalt = 0;
    barn.traverse(() => { totalt++; });
    return {
      navn: barn.name || '',
      type: barn.type || null,
      antall: Math.max(0, totalt - 1),
      synlig: Boolean(barn.visible),
    };
  });
}
// ---- slutt testkrok ----"""

TREFF_MJS = """import { chromium } from './pw.mjs';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

const [,, file, punktFil, navn, ...punktArgs] = process.argv;
if (!file || !punktFil || !navn || punktArgs.length === 0) {
  console.error('bruk: node verktoy/treff.mjs <index.html> <standpunkter.json> <navn> <x,y> [<x,y> ...]');
  process.exit(1);
}

const punkter = punktArgs.map((s) => {
  const m = s.match(/^\\s*(-?\\d+(?:\\.\\d+)?)\\s*,\\s*(-?\\d+(?:\\.\\d+)?)\\s*$/);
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
  await page.waitForFunction(() => typeof window.__gate === 'function' && typeof window.__treff === 'function' && typeof window.__lag === 'function', null, { timeout: 60000 });
  await page.waitForTimeout(4000);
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
    const treff = await page.evaluate(([px, py]) => window.__treff(px, py), [x, y]);
    process.stdout.write(JSON.stringify({ punkt: [x, y], treff }) + '\\n');
  }

  const lag = await page.evaluate(() => window.__lag());
  process.stdout.write(JSON.stringify({ lag }) + '\\n');

  if (feil.length) console.error('JS-feil:', feil.slice(0, 5).join(' | '));
} finally {
  await browser.close();
  server.close();
}
"""


def oppdater_loop(loop_path: Path) -> int:
    tekst = loop_path.read_text(encoding="utf-8")
    anker_treff = [m.start() for m in re.finditer(re.escape(ANKER), tekst)]
    assert len(anker_treff) == 1, f"Forventet nøyaktig ett anker {ANKER!r}, fant {len(anker_treff)}"

    start_idx = anker_treff[0]
    linje_slutt = tekst.find("\n", start_idx)
    if linje_slutt == -1:
        linje_slutt = len(tekst)
    innsett_pos = linje_slutt + 1

    eks_start = tekst.find(START_MARK)
    if eks_start != -1:
        eks_slutt = tekst.find(SLUTT_MARK, eks_start)
        assert eks_slutt != -1, f"Fant {START_MARK!r} uten {SLUTT_MARK!r}"
        eks_slutt_linje = tekst.find("\n", eks_slutt)
        if eks_slutt_linje != -1 and tekst[eks_slutt_linje:eks_slutt_linje + 1] == "\n":
            eks_slutt_linje += 1
        else:
            eks_slutt_linje = eks_slutt + len(SLUTT_MARK)
        ny_tekst = tekst[:eks_start] + KROK_BLOKK + "\n" + tekst[eks_slutt_linje:]
    else:
        ny_tekst = tekst[:innsett_pos] + KROK_BLOKK + "\n" + tekst[innsett_pos:]

    loop_path.write_text(ny_tekst, encoding="utf-8")
    return len(KROK_BLOKK)


def main() -> None:
    her = Path(__file__).resolve().parent
    repo_rot = (her / "../../gemini-ligner").resolve()
    loop_path = repo_rot / "src/15_loop.js"
    treff_path = repo_rot / "verktoy/treff.mjs"

    n_krok = oppdater_loop(loop_path)
    treff_path.parent.mkdir(parents=True, exist_ok=True)
    treff_path.write_text(TREFF_MJS, encoding="utf-8")
    n_treff = len(TREFF_MJS)

    print(f"KROK LAGT INN i 15_loop.js ({n_krok} tegn), treff.mjs skrevet ({n_treff} tegn).")


if __name__ == "__main__":
    main()
# SLUTT FIL
