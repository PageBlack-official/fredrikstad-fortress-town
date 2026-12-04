import { TILSTAND } from './tilstand.js';
import * as THREE from 'three';
import { Q0, map, scene } from './00_oppsett.js';
import { post } from './01_etterbehandling.js';
import { GRAD, U_SOL, solposisjon } from './02_lys.js';
import { waterMat } from './03_bakke-vann-grønt.js';
// ---- været: kartet viser været i Gamlebyen nå (Vegar: «Er det overskyet er det det du ser, er det vinter, vår, sol») ----
// Kilde: Meteorologisk institutt, Locationforecast 2.0 (api.met.no, CC BY 4.0, «Data fra MET Norway»). Hentes ved lasting og hvert
// 15. minutt, mellomlagres i økta. Svarer ikke MET, står kartet i sol som før (ingenting brytes).
// Det været gjør med bildet:
//   skydekke  -> U_SOL.sky (02_lys): solHer() ganges med (1 - sky), så overskyet gir introens gråvær uten kastskygger
//   regn/snø  -> eget lerret over kartet med striper eller fnugg; tetthet etter nedbør per time
//   tåke      -> et lyst slør over kartet
//   årstid    -> U_SOL.aarstid: grønt (plener, trær) får vår-, sommer-, høst- eller vinterfarge etter datoen
//   snødekke  -> U_SOL.sno: tak, bakke og trekroner hvitner når det snør eller er kuldegrader om vinteren
//   kveld     -> U_SOL.natt: når sola er under horisonten i Gamlebyen mørkner byen og papiret, og vinduene lyser (07)
// Test og demo: ?vaer=sol|lettskyet|skyet|regn|sno|taake (fast vær), ?vaer=0 (av), ?aarstid=vaar|sommer|hoest|vinter, ?sno=0..1,
// ?natt=0..1 eller ?tid=HH:MM (kvelden etter sola den tida i dag).
const PUNKT = { lat: 59.2055, lon: 10.9545 };
// Automatiserte tester (Playwright: navigator.webdriver) får alltid sol, sommerfarger og dag, med mindre lenka sier noe annet: reglene skal
// måle det samme bildet hver gang, ikke været eller klokka den kvelden de kjøres (regel 10 målte 0 px kronegrønt i høstfarger).
const TEST = !!navigator.webdriver;
const VAER_AV = Q0.get('vaer') === '0' || (TEST && Q0.get('vaer') === null);
const NAVN = { sol: 'Sol', klart: 'Klart', lettskyet: 'Lettskyet', delvis: 'Delvis skyet', skyet: 'Skyet', regn: 'Regn', sludd: 'Sludd', sno: 'Snø', taake: 'Tåke', torden: 'Torden' };

// MET-symbolet (f.eks. «partlycloudy_day», «lightrainshowers_night») til våre fem størrelser
function fraSymbol(sym, skyProsent, mm, temp){
  const s = (sym || '').replace(/_(day|night|polartwilight)$/, '');
  const v = { sky: Math.min(1, (skyProsent ?? 0) / 100), nedbor: null, mengde: mm || 0, taake: 0, temp, navn: 'sol' };
  if (/fog/.test(s)) { v.taake = 0.55; v.navn = 'taake'; }
  else if (/thunder/.test(s)) { v.nedbor = 'regn'; v.navn = 'torden'; }
  else if (/snow/.test(s)) { v.nedbor = 'sno'; v.navn = 'sno'; }
  else if (/sleet/.test(s)) { v.nedbor = 'sludd'; v.navn = 'sludd'; }
  else if (/rain/.test(s)) { v.nedbor = 'regn'; v.navn = 'regn'; }
  else if (s === 'clearsky' || s === 'fair') v.navn = s === 'fair' ? 'lettskyet' : (/_night$/.test(sym || '') ? 'klart' : 'sol');
  else if (s === 'partlycloudy') v.navn = 'delvis';
  else if (s === 'cloudy') v.navn = 'skyet';
  if (v.nedbor && !v.mengde) v.mengde = /light/.test(s) ? 0.4 : /heavy/.test(s) ? 4 : 1.2;
  return v;
}
const FAST = {
  sol: () => fraSymbol('clearsky', 5, 0, 8), lettskyet: () => fraSymbol('fair', 30, 0, 8), skyet: () => fraSymbol('cloudy', 100, 0, 6),
  regn: () => fraSymbol('rain', 100, 1.5, 6), sno: () => fraSymbol('snow', 100, 1.2, -3), taake: () => fraSymbol('fog', 100, 0, 3),
  delvis: () => fraSymbol('partlycloudy', 45, 0, 8),   // solgløtt (liv.js skyer): 45 % gir ingen demping (skyFor), bare gløttene
};
// ---- valgene i menyen (SOT LIV 2 steg 7, Vegar 20.11: «Legg solnedgang, soloppgang, skyer og dag inn i vær-menyen») ----
// Hvert valg er én visning: lys (sol: 'opp' | 'ned' | 'dag', ingen = sola nå) og vær (en FAST-nøkkel, ingen = været nå). Ett valg om gangen.
// Soloppgang/solnedgang = ?sol=opp|ned&skyer=1 (lav sol med gløtt), Skyer = ?skyer=1 midt på dagen, Dag = høy sol og klart uansett klokke.
// ?vaer=<nøkkel> åpner kartet med valget (test og deling), f.eks. ?vaer=ned.
const VALG = {
  naa: { navn: 'Været nå' },
  opp: { navn: 'Soloppgang', gruppe: 'lys', sol: 'opp', vaer: 'delvis', ikon: 'solgang' },
  dag: { navn: 'Dag', gruppe: 'lys', sol: 'dag', vaer: 'sol', ikon: 'sol' },
  ned: { navn: 'Solnedgang', gruppe: 'lys', sol: 'ned', vaer: 'delvis', ikon: 'solgang' },
  kveld: { navn: 'Kveld', gruppe: 'lys', kveld: true, ikon: 'maane' },
  sol: { navn: 'Sol', gruppe: 'vaer', vaer: 'sol' },
  skyer: { navn: 'Skyer', gruppe: 'vaer', sol: 'dag', vaer: 'delvis', ikon: 'sol' },
  skyet: { navn: 'Skyet', gruppe: 'vaer', vaer: 'skyet' },
  regn: { navn: 'Regn', gruppe: 'vaer', vaer: 'regn' }, sno: { navn: 'Snø', gruppe: 'vaer', vaer: 'sno' }, taake: { navn: 'Tåke', gruppe: 'vaer', vaer: 'taake' },
};
const forValg = k => (k && Object.hasOwn(VALG, k)) ? VALG[k] : (k && FAST[k] ? { navn: k, vaer: k } : null);   // ?vaer=lettskyet o.l. som før
const vaerFor = k => { const p = forValg(k); return p && p.vaer ? FAST[p.vaer]() : null; };

// årstiden etter dato (Fredrikstad): fargen grønt ganges med, og styrken. Sommer er tegningens egne farger.
function aarstidFor(d){
  const tving = Q0.get('aarstid') || (TEST ? 'sommer' : null); const m = d.getMonth() + 1, dag = d.getDate();
  const a = tving || (m <= 2 || m === 12 ? 'vinter' : m <= 5 ? 'vaar' : m <= 8 ? 'sommer' : 'hoest');
  const sen = (m === 11 || (m === 10 && dag > 15));   // seint på høsten: brunere, mindre metning
  return a === 'vinter' ? { navn: a, farge: [0.98, 1.04, 0.94], styrke: 0.6 }          // gråere grønt, lite metning
    : a === 'vaar' ? { navn: a, farge: [0.95, 1.42, 0.62], styrke: 0.45 }              // friskt, lyst grønt
      : a === 'hoest' ? { navn: a, farge: sen ? [1.32, 1.02, 0.58] : [1.55, 1.05, 0.42], styrke: sen ? 0.55 : 0.6 }   // oker og rust; seint på høsten brunere
        : { navn: a, farge: [1, 1, 1], styrke: 0 };
}

// skydekke i bildet: litt skyer gir fortsatt sol og skygger; først over ~45 % dempes sola, og helt overskyet er introens gråvær
const skyFor = v => (v.nedbor || v.taake) ? Math.max(0.85, v.sky) : Math.min(1, Math.max(0, (v.sky - 0.45) / 0.5)) * 0.9;
const snoFor = (v, aar) => { const t = +Q0.get('sno'); if (!isNaN(t) && Q0.get('sno') !== null) return t;
  if (v.nedbor === 'sno') return 0.85; if (v.nedbor === 'sludd') return 0.3; if (aar.navn === 'vinter' && v.temp != null && v.temp <= -1) return 0.6; return 0; };

const VAER = { naa: null, kilde: null, mal: { sky: 0, sno: 0, natt: 0 }, tid: 0, feil: null, kveld: false };
// kvelden: hvor mørkt det er nå, etter solhøyden i Gamlebyen (borgerlig skumring = sola 0° til −6°)
function nattNaa(){
  if (VAER.kveld) return 0.9;
  const t = Q0.get('natt'); if (t !== null && !isNaN(+t)) return +t;
  const s = solNaa(); if (s.kilde === 'test') return 0;
  const h = s.hoyde; return 0.9 * Math.min(1, Math.max(0, (1 - h) / 7));
}
// ---- sola nå (SOT LIV 2): høyde og retning i grader, og om det er morgen. Kilder i rekkefølge:
//   ?sol=opp | ?sol=ned  lav sol uansett klokke (test: Vegar skal se soloppgang og solnedgang klokka 12 en grå dag). Høyden er
//                        ?solh=<grader> (standard 2°), retningen er der sola står i dag når den har den høyden om morgenen / kvelden.
//   ?tid=HH:MM           sola den tida i dag (som før)
//   test (Playwright) uten ?tid/?sol: fast dag (42°, ingen lav sol), så reglene måler det samme bildet
//   ellers               sola nå i Gamlebyen
//   menyen (steg 7)      Soloppgang/Solnedgang = som ?sol=opp|ned, Dag = 42° (den faste dagsola); «Været nå» nullstiller
// SOLVALG er en verdi menyen setter (settSolValg), ikke en konstant: lenka gir startverdien, solgang.js lytter på hendelsen 'solvalg'.
const SOL_Q = Q0.get('sol'), SOLH_Q = Q0.get('solh');
const SOLH = SOLH_Q !== null && !isNaN(+SOLH_Q) ? +SOLH_Q : 2;
const SOLVALG = { modus: SOL_Q === 'opp' || SOL_Q === 'ned' ? SOL_Q : (SOLH_Q !== null && !isNaN(+SOLH_Q) ? 'ned' : null), kilde: '?sol=' + (SOL_Q || 'ned') };
{ const p0 = forValg(Q0.get('vaer')); if (p0 && p0.sol) Object.assign(SOLVALG, { modus: p0.sol, kilde: 'valg:' + Q0.get('vaer') }); }
const solTvinges = () => !!SOLVALG.modus;
function settSolValg(modus, kilde){
  if ((modus || null) === SOLVALG.modus) return;
  SOLVALG.modus = modus || null; SOLVALG.kilde = kilde || ''; window.dispatchEvent(new window.Event('solvalg'));
}
const _azLav = {};   // retningen til den lave sola i dag, per morgen/kveld (regnes én gang)
function solNaa(){
  if (SOLVALG.modus === 'dag') return { hoyde: 42, asimut: 250, morgen: false, kilde: SOLVALG.kilde || 'dag' };
  if (SOLVALG.modus) {
    const morgen = SOLVALG.modus === 'opp', h = SOLH, n = SOLVALG.modus + h;
    // finn tida i dag (morgen eller kveld) der sola står i høyden h; ligger h over dagens høyeste, brukes middag
    if (_azLav[n] === undefined) { const d0 = new Date(); d0.setHours(12, 0, 0, 0); let best = null;
      for (let m = -12 * 60; m <= 12 * 60; m += 4) { if (morgen ? m > 0 : m < 0) continue; const d = new Date(d0.getTime() + m * 60e3), p = solposisjon(d); const e = Math.abs(p.hoyde / GRAD - h); if (!best || e < best.e) best = { e, az: p.asimut / GRAD }; }
      _azLav[n] = best.az; }
    return { hoyde: h, asimut: _azLav[n], morgen, kilde: SOLVALG.kilde };
  }
  let d = new Date(); const tid = Q0.get('tid') || (/^\d{1,2}:\d\d$/.test(SOL_Q || '') ? SOL_Q : null);   // ?sol=HH:MM (14) er også en tid
  if (tid && /^\d{1,2}:\d\d$/.test(tid)) { const [h, m] = tid.split(':'); d.setHours(+h, +m, 0, 0); }
  else if (TEST) return { hoyde: 42, asimut: 250, morgen: false, kilde: 'test' };
  const p = solposisjon(d); return { hoyde: p.hoyde / GRAD, asimut: p.asimut / GRAD, morgen: p.asimut / GRAD < 180, kilde: tid ? '?tid' : 'nå' };
}
// de enkle stoffene (bakken utenfor festningen, oppmerking, gresskanter) har ingen skyggekode: de mørkner her, fra fargen de hadde
let enkle = null;
const NATT_F = new THREE.Color(0.10, 0.13, 0.27);
function enkleStoff(n){
  if (!enkle) { enkle = []; scene.traverse(o => { const ms = o.material ? [].concat(o.material) : [];
    for (const m of ms) if ((m.isMeshBasicMaterial || m.isMeshLambertMaterial) && m.color && m.colorWrite !== false && !m.transparent && !enkle.some(e => e.m === m)) enkle.push({ m, c: m.color.clone() }); }); }
  for (const e of enkle) e.m.color.copy(e.c).lerp(e.c.clone().multiply(NATT_F), n);
}
const PAPIR = new THREE.Color(0xe2e1d6), PAPIR_NATT = new THREE.Color(0x2c3346), _p = new THREE.Color();
async function hent(){
  const fast = Q0.get('vaer');
  if (fast && vaerFor(fast)) { VAER.kilde = 'fast'; return vaerFor(fast); }
  const lagret = (() => { try { const x = JSON.parse(sessionStorage.getItem('vaer') || 'null'); return x && Date.now() - x.t < 15 * 60e3 ? x.v : null; } catch (_) { return null; } })();
  if (lagret) { VAER.kilde = 'met'; return lagret; }
  const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), 6000);
  try {
    const r = await fetch(`https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=${PUNKT.lat}&lon=${PUNKT.lon}`, { signal: ctl.signal });
    if (!r.ok) throw new Error('MET ' + r.status);
    const j = await r.json(); const ts = j.properties.timeseries;
    const naa = Date.now(); const p = ts.reduce((b, x) => Math.abs(new Date(x.time) - naa) < Math.abs(new Date(b.time) - naa) ? x : b, ts[0]);
    const d = p.data.instant.details, n1 = p.data.next_1_hours || p.data.next_6_hours || {};
    const v = fraSymbol(n1.summary && n1.summary.symbol_code, d.cloud_area_fraction, n1.details && n1.details.precipitation_amount, d.air_temperature);
    v.symbol = n1.summary && n1.summary.symbol_code; v.vind = d.wind_speed; v.vindFra = d.wind_from_direction; v.tid = p.time;
    try { sessionStorage.setItem('vaer', JSON.stringify({ t: Date.now(), v })); } catch (_) { /* privat vindu */ }
    VAER.kilde = 'met'; return v;
  } catch (e) { VAER.feil = String(e.message || e); return null; } finally { clearTimeout(t); }
}

// overgangen: verdiene glir mot målet på ~2 s, så været aldri popper inn
let glir = false, glidSist = 0;
function glid(naa){
  const dt = glidSist ? Math.min(200, naa - glidSist) : 16; glidSist = naa;
  const m = VAER.mal, k = 1 - Math.exp(-dt / 550); let igjen = false;   // tidsbasert: like lang overgang på treg og rask maskin (~2 s)
  for (const [u, mal] of [[U_SOL.sky, m.sky], [U_SOL.sno, m.sno], [U_SOL.natt, m.natt]]) { const d = mal - u.value; if (Math.abs(d) > 0.003) { u.value += d * k; igjen = true; } else u.value = mal; }
  post.settNatt(U_SOL.natt.value); enkleStoff(U_SOL.natt.value); _p.copy(PAPIR).lerp(PAPIR_NATT, U_SOL.natt.value / 0.9); scene.background.copy(_p); try { map.setPaintProperty('papir', 'background-color', '#' + _p.getHexString()); } catch (_) { /* stilen er ikke lastet ennå */ }
  TILSTAND.skyggeSkitten = true; map.triggerRepaint();
  if (igjen) requestAnimationFrame(glid); else { glir = false; glidSist = 0; }
}
// ---- vinden (SOT LIV 1 steg 2): én felles verdi for hele kartet, fra MET (wind_speed m/s, wind_from_direction grader, 0 = nord) ----
// TILSTAND.vind = {fart, fra, mot:[x,z]} der mot er retningen vinden blåser mot i modellen (x øst, z = -nord). Bølgene (03), skyskyggene,
// røyken og alt annet som driver, leser den herfra. Fast vær (?vaer=sol osv.) beholder vinden fra MET. ?vind=fart,fra overstyrer
// (test), ?vind=0 slår vinden av (vannet som før).
const VIND_Q = Q0.get('vind');
function settVind(fart, fra){
  if (VIND_Q === '0') { fart = null; fra = null; }
  else if (VIND_Q) { const [f, r] = VIND_Q.split(',').map(Number); if (isFinite(f)) fart = f; if (isFinite(r)) fra = r; }
  const ok = fart != null && fra != null && isFinite(fart) && isFinite(fra);
  const mot = ok ? [Math.sin((fra + 180) * GRAD), -Math.cos((fra + 180) * GRAD)] : [0, 0];
  TILSTAND.vind = { fart: ok ? fart : 0, fra: ok ? fra : null, mot, kilde: VIND_Q ? (VIND_Q === '0' ? 'av' : '?vind') : ok ? 'met' : 'ingen' };
  waterMat.uniforms.vindF.value = ok ? Math.max(0.01, fart) : 0; waterMat.uniforms.vindV.value.set(mot[0], mot[1]);
}
window.__vind = () => TILSTAND.vind;
settVind(null, null);
function settVaer(v){
  const kv = v && v.vind != null ? v : metNaa;   // fast vær har ikke vind: da gjelder vinden fra MET, om den er hentet
  settVind(kv ? kv.vind : null, kv ? kv.vindFra : null);
  const aar = aarstidFor(new Date()); VAER.aarstid = aar.navn;
  U_SOL.aarstid.value.set(aar.farge[0], aar.farge[1], aar.farge[2], aar.styrke);
  VAER.naa = v;
  VAER.mal = v ? { sky: skyFor(v), sno: snoFor(v, aar), natt: nattNaa() } : { sky: 0, sno: snoFor({}, aar), natt: nattNaa() };
  nedbor.sett(v); taake.style.opacity = v ? String(v.taake) : '0'; merke(v);
  if (!glir) { glir = true; requestAnimationFrame(glid); }
}

// ---- nedbør: eget lerret over kartet (striper for regn, fnugg for snø); tegnes bare når det faller noe ----
const nedbor = (() => {
  const c = document.createElement('canvas'); c.id = 'nedbor'; c.setAttribute('aria-hidden', 'true'); document.body.appendChild(c);
  const g = c.getContext('2d'); let type = null, n = 0, deler = [], kjorer = false, vind = 0;
  const str = () => { const d = Math.min(devicePixelRatio, 2); c.width = innerWidth * d; c.height = innerHeight * d; g.setTransform(d, 0, 0, d, 0, 0); };
  addEventListener('resize', str); str();
  const ny = (tilfeldigY) => ({ x: Math.random() * (innerWidth + 200) - 100, y: tilfeldigY ? Math.random() * innerHeight : -20, v: type === 'sno' ? 0.6 + Math.random() * 0.9 : 9 + Math.random() * 6, r: type === 'sno' ? 1.4 + Math.random() * 2.6 : 0, f: Math.random() * 6.28 });
  function steg(){
    if (!type || document.hidden) { kjorer = false; g.clearRect(0, 0, innerWidth, innerHeight); return; }
    g.clearRect(0, 0, innerWidth, innerHeight);
    if (type === 'sno') { g.fillStyle = 'rgba(255,255,255,.88)'; g.beginPath(); for (const p of deler) { p.f += 0.02; p.y += p.v; p.x += Math.sin(p.f) * 0.5 + vind * 0.3; g.moveTo(p.x + p.r, p.y); g.arc(p.x, p.y, p.r, 0, 6.283); if (p.y > innerHeight + 10) Object.assign(p, ny(false)); } g.fill(); }
    else { g.strokeStyle = type === 'sludd' ? 'rgba(235,240,248,.55)' : 'rgba(60,82,118,.5)'; g.lineWidth = 1.3; g.beginPath(); for (const p of deler) { p.y += p.v; p.x += vind; g.moveTo(p.x, p.y); g.lineTo(p.x - vind * 1.6, p.y - p.v * 2.4); if (p.y > innerHeight + 20) Object.assign(p, ny(false)); } g.stroke(); }
    requestAnimationFrame(steg);
  }
  return {
    sett(v){ type = v && v.nedbor ? v.nedbor : null; if (!type) { deler = []; return; }
      vind = v.vind ? Math.max(-3, Math.min(3, (v.vind / 4) * Math.sin(((v.vindFra || 0) + 180) * Math.PI / 180))) : 0.8;
      const tett = Math.min(1, 0.25 + (v.mengde || 1) / 3); n = Math.round((type === 'sno' ? 260 : 420) * tett * Math.min(1.6, Math.max(0.8, innerWidth * innerHeight / 1.2e6)));
      deler = Array.from({ length: n }, () => ny(true)); if (!kjorer) { kjorer = true; requestAnimationFrame(steg); } },
    info: () => ({ type, n: deler.length }),
  };
})();
const taake = document.createElement('div'); taake.id = 'taake'; taake.setAttribute('aria-hidden', 'true'); document.body.appendChild(taake);

// ---- merket oppe til venstre: temperatur og vær nå, med kilden. Trykk åpner valget (vær nå eller et fast vær, til visning) ----
const IKON = {
  sol: '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>',
  sky: '<path d="M7 18h10.5a4 4 0 0 0 .4-8 6 6 0 0 0-11.5 1.5A3.3 3.3 0 0 0 7 18z"/>',
  regn: '<path d="M7 14h10.5a4 4 0 0 0 .4-8 6 6 0 0 0-11.5 1.5A3.3 3.3 0 0 0 7 14z"/><path d="M8.5 17l-1 3M12.5 17l-1 3M16.5 17l-1 3"/>',
  sno: '<path d="M7 14h10.5a4 4 0 0 0 .4-8 6 6 0 0 0-11.5 1.5A3.3 3.3 0 0 0 7 14z"/><path d="M8.5 18.5h.01M12 20h.01M15.5 18.5h.01"/>',
  taake: '<path d="M4 9h16M3 13h18M5 17h14"/>',
  maane: '<path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z"/>',
  solgang: '<path d="M2.5 18h19M6.5 18a5.5 5.5 0 0 1 11 0M12 6.5v2.6M4.9 10.9l1.8 1.8M19.1 10.9l-1.8 1.8"/>',
};
const ikonFor = n => n === 'klart' ? 'maane' : n === 'sol' || n === 'lettskyet' ? 'sol' : n === 'regn' || n === 'sludd' || n === 'torden' ? 'regn' : n === 'sno' ? 'sno' : n === 'taake' ? 'taake' : 'sky';
const merkeEl = document.createElement('button'); merkeEl.id = 'vaer'; merkeEl.type = 'button'; merkeEl.setAttribute('aria-haspopup', 'true'); merkeEl.hidden = true;
const valgEl = document.createElement('div'); valgEl.id = 'vaervalg'; valgEl.setAttribute('role', 'menu'); valgEl.hidden = true;
// to kolonner (iPhone 15, 393×695: menyen blir ca. 330 px høy i stedet for 11 rader): «Været nå» over, så Lys | Vær
const knapp = k => `<button type="button" role="menuitemradio" data-v="${k}">${VALG[k].navn}</button>`;
const gruppe = (g, t) => `<div class="gr" role="group" aria-label="${t}"><p class="g" aria-hidden="true">${t}</p>${Object.keys(VALG).filter(k => VALG[k].gruppe === g).map(knapp).join('')}</div>`;
valgEl.innerHTML = `<p class="t">Vis kartet med</p>${knapp('naa')}<div class="grupper">${gruppe('lys', 'Lys')}${gruppe('vaer', 'Vær')}</div>`
  + `<p class="kilde">Værdata: <a href="https://www.met.no/" target="_blank" rel="noopener">MET Norway</a></p>`;
(document.getElementById('topp') || document.body).append(merkeEl); document.body.append(valgEl);
let valgt = forValg(Q0.get('vaer')) ? Q0.get('vaer') : 'naa', metNaa = null;
VAER.kveld = !!(forValg(valgt) || {}).kveld;
function merke(v){
  valgEl.querySelectorAll('[data-v]').forEach(b => b.setAttribute('aria-checked', String(b.dataset.v === valgt)));
  if (!v) { merkeEl.hidden = true; return; }
  merkeEl.hidden = false;
  const t = v.temp != null && valgt === 'naa' ? `${Math.round(v.temp)}°` : '';
  const p = valgt === 'naa' ? null : forValg(valgt), navn = p && VALG[valgt] ? p.navn : (NAVN[v.navn] || '');   // valgt visning: merket sier valget, ikke «Delvis skyet»
  merkeEl.innerHTML = `<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${IKON[(p && p.ikon) || ikonFor(v.navn)]}</svg><span>${t ? `<b>${t}</b> ` : ''}${navn}</span>`;
  merkeEl.setAttribute('aria-label', `Været i Gamlebyen: ${t} ${navn}${valgt === 'naa' ? '' : ' (valgt visning)'}. Velg vær.`);
  merkeEl.title = valgt === 'naa' ? '' : 'Valgt visning';
}
merkeEl.addEventListener('click', e => { e.stopPropagation(); valgEl.hidden = !valgEl.hidden; merkeEl.setAttribute('aria-expanded', String(!valgEl.hidden)); });
addEventListener('pointerdown', e => { if (!valgEl.hidden && !valgEl.contains(e.target) && e.target !== merkeEl && !merkeEl.contains(e.target)) valgEl.hidden = true; });
// velg en visning mens kartet går: sola (solgang.js glir dit over 4 s) settes før været, så natta (nattNaa) regnes fra den nye sola
function velg(k){
  const p = forValg(k); if (!p) return; valgt = k; VAER.kveld = !!p.kveld;
  settSolValg(p.sol || null, p.sol ? 'valg:' + k : '');
  if (!p.vaer) settVaer(metNaa); else { const v = FAST[p.vaer](); if (metNaa && metNaa.temp != null) v.temp = metNaa.temp; settVaer(v); }
}
valgEl.addEventListener('click', e => { const b = e.target.closest('[data-v]'); if (!b) return; valgEl.hidden = true; merkeEl.setAttribute('aria-expanded', 'false'); velg(b.dataset.v); });

async function oppdater(){ const v = await hent(); if (VAER.kilde === 'met') metNaa = v; if (valgt === 'naa' || !metNaa) settVaer(valgt === 'naa' ? v : (vaerFor(valgt) || metNaa || v)); VAER.tid = Date.now(); }
if (!VAER_AV) { oppdater(); setInterval(() => { if (!document.hidden && Q0.get('vaer') === null) { try { sessionStorage.removeItem('vaer'); } catch (_) { /* */ } oppdater(); } }, 15 * 60e3); }
else settVaer(null);
setInterval(() => { const n = nattNaa(); if (Math.abs(n - VAER.mal.natt) > 0.01) { VAER.mal.natt = n; if (!glir) { glir = true; requestAnimationFrame(glid); } } }, 60e3);
document.addEventListener('visibilitychange', () => { if (!document.hidden && VAER.naa && VAER.naa.nedbor) nedbor.sett(VAER.naa); });

window.__vaer = () => ({ natt: U_SOL.natt.value, naa: VAER.naa, kilde: VAER.kilde, feil: VAER.feil, aarstid: VAER.aarstid, sky: U_SOL.sky.value, sno: U_SOL.sno.value, mal: VAER.mal, nedbor: nedbor.info(), valgt, sol: SOLVALG.modus });
window.__velgVaer = velg;   // test: samme vei som et trykk i menyen
export { VAER, settVaer, aarstidFor, fraSymbol, solNaa, solTvinges };
