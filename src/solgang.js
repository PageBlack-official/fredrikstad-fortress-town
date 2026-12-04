// ---- solgangen (SOT LIV 2, Vegar 20.11: «solgipp gjennom skyer, solnedgang soloppgang … bygg det imponerende») ----
// Når sola står lavt, går lyset fra hvitt til gull, oransje og rosa, skyggesiden mot blått og fiolett, veggene mot sola gløder, skyggene
// blir lange, papiret rundt byen blir himmel, og elva får en gullstripe mot sola. Morgenen er kjøligere og klarere, kvelden varmere og dypere.
//
// Grensene (solhøyden i grader, fra 23_vaer solNaa): over +12° er alt som før. +12 → +7 hvitt til gull, +7 → +3 gull, +3 → +0,5 oransje,
// +0,5 → −2 rosa (sola i horisonten), −2 → −4,5 fiolett og blått, så tar natta over (23_vaer: natt fra +1° til −6°, vinduene tennes).
// Himmelen kommer inn fra +14° og går over i nattpapiret ved −7°.
//
// Formelen (F2): fargene ligger i blekkpasset (01 gyllen/himmel) og i vannets stoff (03), lyset i 3D-passet (sola flyttes). Alt dette
// endres bare når sola har flyttet seg merkbart (kontroll hvert 30. s, ny tegning når høyden har gått 0,25° eller været har skiftet),
// og da tegnes ett fullt bilde. I ro ellers: ingen 3D-pass. Det som driver (gløttene, strålene på bakken) ligger i sluttpasset (liv.js).
//
// Brytere: ?gyllen=0 (ingen farge, ingen lang skygge), ?himmel=0 (papiret som før, vannet speiler ikke himmelen), ?straaler=0.
// Test: ?sol=opp | ?sol=ned [&solh=grader] setter lav sol uansett klokke (23_vaer). ?tid=HH:MM som før.
// Menyen (steg 7): Soloppgang/Dag/Solnedgang setter sola mens kartet går (23_vaer settSolValg -> hendelsen 'solvalg'). Bildet glir da
// over 4 s fra det som står i bildet (høyde, retning, morgen/kveld og været blandes), også om man bytter igjen midt i en glidning.
import * as THREE from 'three';
import { TILSTAND } from './tilstand.js';
import { Q0, SOL_FAST, map } from './00_oppsett.js';
import { post } from './01_etterbehandling.js';
import { GRAD, SOL, U_SOL, setSol } from './02_lys.js';
import { waterMat } from './03_bakke-vann-grønt.js';
import { VAER, solNaa, solTvinges } from './23_vaer.js';

const GYLLEN = Q0.get('gyllen') !== '0', HIMMEL = Q0.get('himmel') !== '0', STRAALER = Q0.get('straaler') !== '0';
const TVING = solTvinges;   // en verdi menyen kan sette (23_vaer SOLVALG), ikke lenger en konstant fra adressen
// skyggene: sola i 3D-passet går ikke lavere enn dette (målt i rapport/liv2: under ca. 5° blir skyggekartets teksler så lange langs
// lyset at kantene trapper seg; 6° gir skygger ca. 9,5 ganger høyden). Fargene følger den ekte høyden.
const SKYGGE_MIN = +(Q0.get('skyggemin') || 6);

// fargene ved solnedgang (skjermverdier, sRGB): [høyde, lys (ganges på solsiden), skygge (ganges på skyggesiden), himmellys (ganges på alt),
//   horisont mot sola, horisont bort fra sola, senit, skyenes underside, skyenes topp]
const NED = [
  [12, [1, 1, 1], [1, 1, 1], [1, 1, 1], [0.95, 0.92, 0.84], [0.86, 0.89, 0.92], [0.76, 0.84, 0.93], [0.97, 0.95, 0.90], [0.86, 0.86, 0.88]],
  [7, [1.10, 1.02, 0.86], [0.92, 0.93, 1.00], [1.00, 0.97, 0.92], [1.00, 0.86, 0.58], [0.84, 0.86, 0.92], [0.64, 0.76, 0.92], [1.00, 0.86, 0.62], [0.80, 0.78, 0.82]],
  [3, [1.20, 0.96, 0.70], [0.82, 0.82, 0.98], [0.97, 0.90, 0.84], [1.00, 0.70, 0.36], [0.86, 0.78, 0.86], [0.50, 0.62, 0.86], [1.00, 0.66, 0.38], [0.70, 0.64, 0.74]],
  [0.5, [1.24, 0.86, 0.64], [0.74, 0.72, 0.96], [0.92, 0.82, 0.80], [1.00, 0.52, 0.28], [0.90, 0.66, 0.76], [0.40, 0.46, 0.76], [1.00, 0.52, 0.36], [0.60, 0.50, 0.66]],
  [-2, [1.16, 0.82, 0.86], [0.70, 0.66, 0.92], [0.90, 0.82, 0.88], [0.96, 0.44, 0.34], [0.68, 0.52, 0.72], [0.28, 0.30, 0.58], [0.98, 0.48, 0.58], [0.46, 0.38, 0.56]],
  [-4.5, [1.04, 0.90, 1.00], [0.84, 0.84, 0.96], [0.96, 0.94, 0.98], [0.62, 0.34, 0.42], [0.34, 0.30, 0.50], [0.18, 0.20, 0.40], [0.56, 0.32, 0.48], [0.28, 0.26, 0.40]],
  [-7, [1, 1, 1], [1, 1, 1], [1, 1, 1], [0.20, 0.22, 0.32], [0.17, 0.20, 0.27], [0.17, 0.20, 0.27], [0.20, 0.20, 0.30], [0.17, 0.19, 0.27]],
];
// morgenen: samme forløp, men kjøligere og klarere (mindre rødt, mer blått, litt mindre metning, litt lysere himmellys)
const kjol = (c, k) => { const l = (c[0] + c[1] + c[2]) / 3; return [(c[0] + (l - c[0]) * 0.15 * k) * (1 - 0.05 * k), c[1] + (l - c[1]) * 0.15 * k, (c[2] + (l - c[2]) * 0.15 * k) * (1 + 0.07 * k)]; };
const OPP = NED.map(([h, ...cs]) => [h, ...cs.map((c, i) => i === 2 ? kjol(c, 1).map(v => Math.min(1.04, v * 1.04)) : kjol(c, 1))]);

function palett(tab, h){
  if (h >= tab[0][0]) return tab[0].slice(1); if (h <= tab[tab.length - 1][0]) return tab[tab.length - 1].slice(1);
  let i = 0; while (h < tab[i + 1][0]) i++;
  const [a, b] = [tab[i], tab[i + 1]], u = THREE.MathUtils.smoothstep((a[0] - h) / (a[0] - b[0]), 0, 1);
  return a.slice(1).map((c, k) => c.map((v, j) => v + (b[k + 1][j] - v) * u));
}
const ss = (x, a, b) => THREE.MathUtils.smoothstep(x, Math.min(a, b), Math.max(a, b)) * (a < b ? 1 : -1) + (a < b ? 0 : 1);   // smoothstep som tåler a > b

// tilstanden: målet (regnet fra sola nå) og det som står i bildet (glir mot målet ved store skift)
const SG = { h: 42, az: 250, morgen: false, kilde: '', g: 0, hs: 0, lav: 0, vaerK: 1, oppdatert: 0, tegninger: 0, glir: false };
const _c = new THREE.Color(), _v = new THREE.Vector3();
const lin = (dst, c) => dst.setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace);   // skjermverdi -> lineær (three gjør om)
const SKY_GLOTT = { lys: new THREE.Color(1.16, 1.10, 0.97), sky: new THREE.Color(0.80, 0.83, 0.94) };   // dagens gløtt (liv.js leser SG.glott)
SG.glott = { lys: SKY_GLOTT.lys.clone(), sky: SKY_GLOTT.sky.clone() };

// regner verdiene for en solhøyde og legger dem i uniformene (blekkpasset, vannet) og i 3D-sola. mo: 1 morgen, 0 kveld (blandes i glidning)
let vist = null;   // det som sist ble lagt i bildet {h, az, mo, vk}: en glidning starter herfra
function legg(h, az, mo, k3){
  const U = post.blekkU(), W = waterMat.uniforms; mo = +mo; vist = { h, az, mo, vk: SG.vaerK };
  const pn = mo < 1 ? palett(NED, h) : null, po = mo > 0 ? palett(OPP, h) : null;
  const [lys, sk, amb, hSol, hMot, sen, skyU, skyT] = !po ? pn : !pn ? po : pn.map((c, k) => c.map((v, j) => v + (po[k][j] - v) * mo));
  const vk = SG.vaerK;
  const g = GYLLEN ? ss(h, 12, 7) * (1 - ss(h, -2.5, -6)) * vk : 0;   // ut mens natta (23_vaer, +1° til −6°) tar over, så de ikke mørkner dobbelt
  const hs = HIMMEL ? ss(h, 14, 9) * (1 - ss(h, -6, -8)) : 0;
  SG.g = g; SG.hs = hs; SG.lav = GYLLEN ? ss(h, 9, 4) * (1 - ss(h, -1, -3.5)) * vk : 0;
  U.uG.value = g; lin(U.uGLys.value, lys); lin(U.uGSkygge.value, sk); lin(U.uGAmb.value, amb);
  // solretningen for fargene: den ekte, aldri under horisonten
  const he = Math.max(h, 0.5) * GRAD, a = az * GRAD; _v.set(Math.sin(a) * Math.cos(he), Math.sin(he), -Math.cos(a) * Math.cos(he)); U.uSolV.value.copy(_v); W.uSolV.value.copy(_v);
  // himmelen: under overskyet blir den grå (fargene blandes mot gråtonen)
  const graa = c => { const l = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]; return c.map(v => v + (l - v) * (1 - vk) * 0.8); };
  U.uHS.value = hs; lin(U.uHSol.value, graa(hSol)); lin(U.uHMot.value, graa(hMot)); lin(U.uHSen.value, graa(sen)); lin(U.uHSkyU.value, graa(skyU)); lin(U.uHSkyT.value, graa(skyT));
  const sky = VAER.naa ? VAER.naa.sky : (TVING() ? 0.45 : 0);
  U.uHSkyM.value = hs > 0 ? THREE.MathUtils.clamp(0.18 + 0.5 * sky, 0, 0.75) : 0;
  U.uStr.value = STRAALER ? SG.lav * Math.min(1, U.uHSkyM.value * 2.5) : 0;
  // vannet speiler himmelen; speilingen toner ut mens natta (23_vaer) mørkner vannet, så det ikke skifter farge i ett hopp
  W.uHS.value = hs * vk * (1 - ss(h, -1, -4.5)); W.uHSol.value.copy(U.uHSol.value); W.uHMot.value.copy(U.uHMot.value); W.uHSen.value.copy(U.uHSen.value);
  const gull = GYLLEN ? ss(h, 10, 5) * (1 - ss(h, 0, -2.5)) * vk : 0;
  lin(_c, hSol.map(v => Math.min(1, v * 1.12))); W.uGull.value.set(_c.r, _c.g, _c.b, gull);
  // gløttene (liv.js): gull i lyset, blått og fiolett i skyggen
  const l = SG.lav; SG.glott.lys.setRGB(1.16 + (1.18 - 1.16) * l, 1.10 + (1.00 - 1.10) * l, 0.97 + (0.84 - 0.97) * l);
  SG.glott.sky.setRGB(0.80 + (0.76 - 0.80) * l, 0.83 + (0.72 - 0.83) * l, 0.94 + (0.88 - 0.94) * l);   // fiolett og mørkere, ikke blåere: 0,98 i blått ga en elektrisk blå kile på vannet ved soloppgang (CEO 20.11)
  // 3D-sola: blandes fra den faste (250°, 42°) mot den ekte lave sola (k3), med skyggene aldri lavere enn SKYGGE_MIN
  if (SOL_FAST && GYLLEN && k3 > 0) {
    const f = [Math.sin(250 * GRAD) * Math.cos(42 * GRAD), Math.sin(42 * GRAD), -Math.cos(250 * GRAD) * Math.cos(42 * GRAD)];
    const hm = Math.max(h, SKYGGE_MIN) * GRAD, r = [Math.sin(a) * Math.cos(hm), Math.sin(hm), -Math.cos(a) * Math.cos(hm)];
    _v.set(f[0] + (r[0] - f[0]) * k3, f[1] + (r[1] - f[1]) * k3, f[2] + (r[2] - f[2]) * k3).normalize();
    setSol(Math.atan2(_v.x, -_v.z), Math.asin(_v.y));
  } else if (SOL_FAST && GYLLEN && !dagsol()) setSol(250 * GRAD, 42 * GRAD);   // over +12° (Dag i menyen): tilbake til den faste dagsola, nøyaktig
}
const dagsol = () => Math.abs(SOL.asimut - 250 * GRAD) < 1e-6 && Math.abs(SOL.hoyde - 42 * GRAD) < 1e-6;

// er sola lav nok til at noe skjer? (ellers står alt som før, og ingen tegning trengs)
const k3For = h => ss(h, 12, 6);
let staar = null;   // det som står i bildet: {h, az, morgen, vk}; null = dag eller natt, ingenting lagt på
const aktiv = h => h < 14.5 && h > -8.5;
// været: målet (VAER.mal.sky), ikke verdien som glir, så en glidning går rett dit
function maal(){ const s = solNaa(); const vk = TVING() ? 1 : THREE.MathUtils.clamp(1 - VAER.mal.sky * 0.9, 0, 1); return { h: s.hoyde, az: s.asimut, morgen: s.morgen, kilde: s.kilde, vk }; }
function sjekk(meny){
  const m = maal(); SG.kilde = m.kilde; SG.h = m.h; SG.az = m.az; SG.morgen = m.morgen;
  if (SG.glir && !meny) return;                                             // glidningen sjekker selv når den er ferdig
  if (!staar && !aktiv(m.h) && !(meny && vist && aktiv(vist.h))) return;    // dag eller natt: ingenting å gjøre
  if (!meny && staar && Math.abs(m.h - staar.h) < 0.25 && Math.abs(m.az - staar.az) < 0.5 && Math.abs(m.vk - staar.vk) < 0.05 && m.morgen === staar.morgen) return;
  if (!TILSTAND.introDone && !TVING()) return;                              // introen eier sola til den er ferdig
  const stort = meny || !staar || Math.abs(m.vk - staar.vk) > 0.15 || Math.abs(m.h - staar.h) > 1.5;
  if (stort && (staar || meny || !TVING())) return gli(m, meny ? 4000 : 2500);   // første gang etter introen: glir inn fra dag
  sett(m);
}
function sett(m){ SG.vaerK = m.vk; legg(m.h, m.az, m.morgen, k3For(m.h)); staar = aktiv(m.h) ? { ...m } : null; SG.oppdatert = performance.now(); SG.tegninger++; map.triggerRepaint(); }
// store skift (første gang, været snur, valg i menyen): glidning fra det som står i bildet, ett fullt bilde per bilde i 2,5–4 s (sjelden).
// Høyden glir bare i båndet der noe skjer (+14,5° til −9°), retningen den korte veien, morgen/kveld og været blandes. Et nytt valg midt i
// en glidning starter en ny fra der bildet er, så ingenting hopper.
let glidId = 0;
function gli(til, T){
  const id = ++glidId; SG.glir = true; const t0 = performance.now();
  const kl = h => THREE.MathUtils.clamp(h, -9, 14.5);
  const fra = vist ? { ...vist } : { h: 20, az: til.az, mo: +til.morgen, vk: til.vk };
  const h0 = kl(fra.h), h1 = kl(til.h), dAz = ((til.az - fra.az + 540) % 360) - 180, mo1 = +til.morgen;
  const steg = () => { if (id !== glidId) return;
    const u = Math.min(1, (performance.now() - t0) / T), k = u * u * (3 - 2 * u);
    SG.vaerK = fra.vk + (til.vk - fra.vk) * k; const h = h0 + (h1 - h0) * k;
    legg(h, fra.az + dAz * k, fra.mo + (mo1 - fra.mo) * k, k3For(h)); map.triggerRepaint();
    if (u < 1) requestAnimationFrame(steg);
    else { SG.glir = false; legg(til.h, til.az, til.morgen, k3For(til.h)); staar = aktiv(til.h) ? { ...til } : null; SG.tegninger++; SG.oppdatert = performance.now(); sjekk(); } };
  requestAnimationFrame(steg);
}
// ved lasting: tvunget lav sol settes med en gang (introen er da av, 15_loop SOLINTRO); ellers etter introen
if (TVING()) { const m = maal(); sett(m); }
addEventListener('solvalg', () => sjekk(true));   // menyen (23_vaer): gli til det nye lyset nå
setInterval(sjekk, 30e3);
// introen er ferdig eller været har skiftet: sjekk med en gang (billig: bare tall), ikke vent 30 s
let sistIntro = TILSTAND.introDone, sistSky = VAER.mal.sky;
setInterval(() => { if (TILSTAND.introDone !== sistIntro || Math.abs(VAER.mal.sky - sistSky) > 0.05) { sistIntro = TILSTAND.introDone; sistSky = VAER.mal.sky; sjekk(); }
  // introen setter sola tilbake til 250°/42° når den er ferdig: legg den lave sola på igjen
  if (staar && SOL_FAST && GYLLEN && k3For(staar.h) > 0 && !SG.glir && TILSTAND.introDone && dagsol()) sett(staar); }, 1000);
sjekk();

window.__solgang = () => ({ h: +SG.h.toFixed(2), az: +SG.az.toFixed(1), morgen: SG.morgen, kilde: SG.kilde, gyllen: +SG.g.toFixed(3), himmel: +SG.hs.toFixed(3), lav: +SG.lav.toFixed(3),
  vaer: +SG.vaerK.toFixed(2), tegninger: SG.tegninger, sol3d: [+(SOL.asimut / GRAD).toFixed(1), +(SOL.hoyde / GRAD).toFixed(1)], brytere: { gyllen: GYLLEN, himmel: HIMMEL, straaler: STRAALER } });
export { SG as SOLGANG, STRAALER };
