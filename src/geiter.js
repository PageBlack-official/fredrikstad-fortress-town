// ---- geitene ved Krutthuset (PAG-1789, Vegar 23.11: «Det er geiter som bor her. Det hadde vært fett å få med i kartet.») ----
// Noen få geiter i beitet (data/geiter.json: beitet, startplass, farge og flekk per geit). Én lavpolyform (kropp, hode, ører, horn,
// fire korte bein, hale) i ett instansert nett: ett tegnekall for alle. Hodet senkes (beiter) og beina svinger (går) i skyggeleggeren
// fra to tall per geit, så det koster ingen geometri.
// Livet: de beiter, løfter hodet, snur seg sakte og går et par meter av og til, innenfor beitet. Nettet ligger på lag LIV (15_loop) og
// skjules i frysebildet som fergene, så når kartet står, tegnes bare beitet på nytt (livbilde), ikke byen. De står i ro når
// bevegelse er redusert (systeminnstillingen), livtrinnet er 0, kartet er for langt unna til at de synes, eller ?geiter=ro.
// ?geiter=0 tar dem ut. Ingen lyd, ingen kastskygge (skyggekartet tegnes ikke i livbildene).
import * as THREE from 'three';
import { SENERE, TILSTAND, registrer } from './tilstand.js';
import { BERORING, DATA, Q0, cam, renderer, scene } from './00_oppsett.js';
import { GL_SOL_F, GL_SOL_V, glSolVMain } from './02_lys.js';
import { BK, bakke } from './03_bakke-vann-grønt.js';

const G = DATA.geiter, Q = Q0.get('geiter');
const LIV = 2;   // lag LIV i 15_loop
const REDUSERT = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const tom = { grupper: [], oppdater() {}, puls: () => false, treff: () => null, info: () => ({ antall: 0 }) };

function lag() {
  if (!G || !G.geiter || !G.geiter.length || Q === '0') return tom;
  const B = G.beite, N = G.geiter.length, S = 1.15;   // S: litt over naturlig størrelse (mankehøyde ca. 0,75 m)
  const grunn = (x, y) => BK ? bakke(x, y) : 0;
  const inne = (x, y) => { let c = false; for (let i = 0, j = B.length - 1; i < B.length; j = i++) { const [xi, yi] = B[i], [xj, yj] = B[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; };

  // ---- formen: bokser slått sammen, med sone (0 pels, 1 flekk, 2 horn/klauv), hode (1 = følger hodet) og bein (+1/−1 svinger motsatt) ----
  const pos = [], nor = [], sone = [], hode = [], bein = [];
  function boks(w, h, d, x, y, z, rz, s, ho = 0, be = 0) {
    const g = new THREE.BoxGeometry(w, h, d).toNonIndexed(); if (rz) g.rotateZ(rz); g.translate(x, y, z);
    const p = g.getAttribute('position'), n = g.getAttribute('normal');
    for (let i = 0; i < p.count; i++) { pos.push(p.getX(i), p.getY(i), p.getZ(i)); nor.push(n.getX(i), n.getY(i), n.getZ(i)); sone.push(s); hode.push(ho); bein.push(be); } }
  boks(0.50, 0.40, 0.36, 0.20, 0.60, 0, 0, 0);            // brystet og forparten
  boks(0.46, 0.40, 0.37, -0.25, 0.60, 0, 0, 1);           // bakparten (flekken)
  boks(0.17, 0.34, 0.17, 0.44, 0.84, 0, -0.55, 0, 1);     // halsen
  boks(0.30, 0.17, 0.16, 0.62, 0.98, 0, -0.25, 1, 1);     // hodet (flekken)
  boks(0.10, 0.04, 0.06, 0.54, 1.04, 0.12, 0.3, 0, 1); boks(0.10, 0.04, 0.06, 0.54, 1.04, -0.12, 0.3, 0, 1);   // ørene
  boks(0.04, 0.20, 0.04, 0.50, 1.15, 0.045, 0.65, 2, 1); boks(0.04, 0.20, 0.04, 0.50, 1.15, -0.045, 0.65, 2, 1);   // hornene, bøyd bakover
  boks(0.04, 0.09, 0.04, 0.72, 0.86, 0, 0, 0, 1);         // skjegget
  boks(0.05, 0.13, 0.05, -0.50, 0.84, 0, 0.6, 0);         // halen
  for (const [x, z, s] of [[0.31, 0.11, 1], [0.31, -0.11, -1], [-0.33, 0.11, -1], [-0.33, -0.11, 1]]) {   // korte bein, diagonalt parvis
    boks(0.08, 0.36, 0.08, x, 0.24, z, 0, 0, 0, s); boks(0.085, 0.07, 0.085, x, 0.035, z, 0, 2, 0, s); }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('aSone', new THREE.Float32BufferAttribute(sone, 1)); geo.setAttribute('aHode', new THREE.Float32BufferAttribute(hode, 1));
  geo.setAttribute('aBein', new THREE.Float32BufferAttribute(bein, 1));
  const aFlekk = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3), aAnim = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3);
  aAnim.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('aFlekk', aFlekk); geo.setAttribute('aAnim', aAnim);

  // ---- tegnestilen: to toner som trærne (lys solside, kjølig skyggeside), sola og kastskyggene fra 02, kveld og gråvær ----
  const m = new THREE.ShaderMaterial({ lights: true, uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.lights, {}]),
    vertexShader: GL_SOL_V + `attribute float aSone, aHode, aBein; attribute vec3 aFlekk, aAnim; varying vec3 vN; varying vec3 vCol; varying float vSone; varying vec3 vFl;
      vec2 rot(vec2 p, vec2 o, float a){ float c=cos(a), s=sin(a); p-=o; return o+vec2(c*p.x-s*p.y, s*p.x+c*p.y); }
      void main(){ vec3 p=position, n=normal;
        if(aHode>0.5){ float a=-aAnim.x*1.05; p.xy=rot(p.xy, vec2(0.36,0.80), a); n.xy=rot(n.xy, vec2(0.), a); }        // beiter: hals og hode ned
        if(abs(aBein)>0.5){ float a=aBein*sin(aAnim.y)*0.42*aAnim.z; p.xy=rot(p.xy, vec2(p.x>0.?0.31:-0.33,0.42), a); }  // går: beina svinger
        vec4 wp=modelMatrix*instanceMatrix*vec4(p,1.); vN=normalize(mat3(modelMatrix)*mat3(instanceMatrix)*n);
        vCol=vec3(1.);
        #ifdef USE_INSTANCING_COLOR
        vCol=instanceColor;
        #endif
        vSone=aSone; vFl=aFlekk; gl_Position=projectionMatrix*viewMatrix*wp;` + glSolVMain('wp', 'vN') + `}`,
    fragmentShader: GL_SOL_F + `varying vec3 vN; varying vec3 vCol; varying float vSone; varying vec3 vFl;
      void main(){ vec3 base = vSone<0.5 ? vCol : vSone<1.5 ? vFl : vec3(0.20,0.18,0.16);
        float w=dot(normalize(mat3(viewMatrix)*normalize(vN)),solRetning())*0.5+0.5; w=mix(w, w*0.55, (1.-skyggeMask())*0.85);
        vec3 c=mix(base*vec3(0.58,0.64,0.72), base*vec3(1.06,1.03,0.98), smoothstep(0.44,0.50,w));
        c=mix(graavaer(c), c, solHer(vWq)); c=mix(c, snoPaa(c, normalize(vN).y*1.3), 0.5); c=kveld(c);
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
      }` });
  const im = new THREE.InstancedMesh(geo, m, N); im.castShadow = false; im.receiveShadow = true; im.frustumCulled = false;
  im.layers.enable(LIV); im.userData.geiter = true;
  const lin = c => new THREE.Color().setRGB(...c.map(v => v / 255), THREE.SRGBColorSpace);   // dataene er skjermfarger (sRGB)
  // beitets boks: livbildets rektangel (01) er beitet, og står stille så lenge kartet står
  { let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, h0 = 1e9, h1 = -1e9; for (const [x, y] of B) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); const h = grunn(x, y); h0 = Math.min(h0, h); h1 = Math.max(h1, h); }
    im.boundingBox = new THREE.Box3(new THREE.Vector3(x0 - 0.8, h0 - 0.2, -y1 - 0.8), new THREE.Vector3(x1 + 0.8, h1 + 1.6, -y0 + 0.8)); }
  const grp = new THREE.Group(); grp.add(im); grp.userData.geiter = true; scene.add(grp);

  // ---- tilstanden per geit: beiter, står, snur, går. Tilfeldig, men fast fro per geit, og tida er klokka (ikke bildetakten) ----
  let fro = 7; const rnd = () => { fro = (fro * 16807) % 2147483647; return fro / 2147483647; };
  const GT = G.geiter.map((g, i) => { im.setColorAt(i, lin(g.farge)); const f = lin(g.flekk || g.farge); aFlekk.setXYZ(i, f.r, f.g, f.b);
    return { x: g.x, y: g.y, a: (g.retn || 0) * Math.PI / 180, mal: null, malA: null, mod: 'beiter', igjen: 2 + rnd() * 8, beit: 1, fase: rnd() * 6, gang: 0 }; });
  if (im.instanceColor) im.instanceColor.needsUpdate = true;
  const d = new THREE.Object3D();
  function skriv() { GT.forEach((g, i) => { d.position.set(g.x, grunn(g.x, g.y), -g.y); d.rotation.set(0, g.a, 0); d.scale.setScalar(S); d.updateMatrix(); im.setMatrixAt(i, d.matrix); aAnim.setXYZ(i, g.beit, g.fase, g.gang); });
    im.instanceMatrix.needsUpdate = true; aAnim.needsUpdate = true; }
  skriv();
  const vinkel = a => Math.atan2(Math.sin(a), Math.cos(a));
  function nyttMaal(g) {   // et punkt 1,5–3 m unna, inne i beitet og minst 1,2 m fra de andre
    for (let k = 0; k < 12; k++) { const r = 1.5 + rnd() * 1.5, v = g.a + (rnd() - 0.5) * 2.4, x = g.x + Math.cos(v) * r, y = g.y + Math.sin(v) * r;
      if (inne(x, y) && GT.every(o => o === g || Math.hypot(o.x - x, o.y - y) > 1.2)) return [x, y]; }
    return null; }
  // modellens x/y og three-vinkelen: geita ser langs +x lokalt; rotation.y = a betyr retning (cos a, sin a) i (x, y) (z = −y)
  function steg(g, dt) {
    g.igjen -= dt;
    if (g.mod === 'beiter' || g.mod === 'staar') { g.beit += ((g.mod === 'beiter' ? 1 : 0) - g.beit) * Math.min(1, dt * 1.6); g.gang = Math.max(0, g.gang - dt * 3);
      if (g.igjen <= 0) { const r = rnd();
        if (g.mod === 'beiter' && r < 0.45) { g.mod = 'staar'; g.igjen = 1.5 + rnd() * 3; }
        else if (r < 0.75) { const m_ = nyttMaal(g); if (m_) { g.mal = m_; g.malA = Math.atan2(m_[1] - g.y, m_[0] - g.x); g.mod = 'snur'; } else { g.malA = g.a + (rnd() - 0.5) * 2; g.mal = null; g.mod = 'snur'; } }
        else { g.mod = 'beiter'; g.igjen = 4 + rnd() * 9; } } }
    else if (g.mod === 'snur') { g.beit += (0 - g.beit) * Math.min(1, dt * 2); const dv = vinkel(g.malA - g.a), w = 0.7 * dt;   // snur seg sakte (ca. 40°/s)
      g.a += Math.abs(dv) < w ? dv : Math.sign(dv) * w; g.gang = Math.min(0.5, g.gang + dt * 2); g.fase += dt * 5;
      if (Math.abs(dv) < 0.02) { if (g.mal) g.mod = 'gaar'; else { g.mod = 'beiter'; g.igjen = 4 + rnd() * 8; } } }
    else if (g.mod === 'gaar') { const dx = g.mal[0] - g.x, dy = g.mal[1] - g.y, L = Math.hypot(dx, dy), v = 0.45 * dt;   // går i 0,45 m/s
      g.gang = Math.min(1, g.gang + dt * 3); g.fase += dt * 7; g.beit = Math.max(0, g.beit - dt * 2);
      if (L <= v) { g.x = g.mal[0]; g.y = g.mal[1]; g.mal = null; g.mod = 'beiter'; g.igjen = 5 + rnd() * 10; }
      else { const nx = g.x + dx / L * v, ny = g.y + dy / L * v; if (inne(nx, ny)) { g.x = nx; g.y = ny; g.a = Math.atan2(dy, dx); } else { g.mal = null; g.mod = 'staar'; g.igjen = 2; } } }
  }
  // ---- synes de? Beitets rektangel på skjermen må være minst ca. 60 px bredt (en geit da ca. 3 px), og i bildet ----
  const _bx = im.boundingBox, _p = new THREE.Vector3();
  function synlig() { let x0 = 2, x1 = -2, y0 = 2, y1 = -2, foran = false;
    for (let i = 0; i < 8; i++) { _p.set(i & 1 ? _bx.max.x : _bx.min.x, i & 2 ? _bx.max.y : _bx.min.y, i & 4 ? _bx.max.z : _bx.min.z).applyMatrix4(cam.matrixWorldInverse);
      if (_p.z < 0) foran = true; _p.applyMatrix4(cam.projectionMatrix); x0 = Math.min(x0, _p.x); x1 = Math.max(x1, _p.x); y0 = Math.min(y0, _p.y); y1 = Math.max(y1, _p.y); }
    if (!foran || x1 < -1 || x0 > 1 || y1 < -1 || y0 > 1) return false;
    const c = renderer.domElement; return (x1 - x0) * 0.5 * (c.clientWidth || c.width) > 60; }
  const lever = () => Q !== 'ro' && !REDUSERT && TILSTAND.livTrinn >= 1;
  const INFO = { antall: N, bilder: 0, sist: 0, lever: false, synlig: false };
  let sist = 0;
  function oppdater() {   // kalles hvert bilde (liv.js); dt fra klokka, kappet til 0,2 s (en fane i bakgrunnen hopper ikke)
    const naa = performance.now(), dt = sist ? Math.min(0.2, (naa - sist) / 1000) : 0; sist = naa;
    INFO.lever = lever(); INFO.synlig = INFO.lever && synlig();
    if (!INFO.synlig || dt <= 0) return;
    GT.forEach(g => steg(g, dt)); skriv(); INFO.bilder++;
  }
  // ber om et livbilde (15_loop) bare når de lever og synes; 15 bilder/s holder for dyr som går 0,45 m/s (berøring: 10/s som vannet)
  let pulsSist = 0;
  function puls() { if (!INFO.synlig) return false; const naa = performance.now(); if (naa - pulsSist < (BERORING ? 100 : 66)) return false; pulsSist = naa; return true; }
  function treff(ray) { const h = ray.intersectObject(im, false)[0]; return h ? G.hus : null; }
  window.__geiter = () => ({ ...INFO, geiter: GT.map(g => ({ x: +g.x.toFixed(2), y: +g.y.toFixed(2), retn: Math.round(g.a * 180 / Math.PI), mod: g.mod, inne: inne(g.x, g.y) })) });
  return { grupper: [grp], oppdater, puls, treff, info: () => INFO };
}
const GEITER = lag();
registrer({ geiter: () => GEITER });
export { GEITER };
