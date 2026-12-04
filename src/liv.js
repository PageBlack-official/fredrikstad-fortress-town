// ---- livet over byen (SOT LIV 1, Vegar 19.11: «fugler, lys som slipper gjennom skyene, mer liv i vannet …») ----
// Effektene som ikke bor i vannet (03) eller i fergene (22). Hver effekt har egen av-bryter (?skyer=0 …) og krever et livtrinn
// (15_loop, F4: 0 bare vann, 1 noe liv, 2 alt). Alt driver med den felles vinden (TILSTAND.vind, 23_vaer). Livet skal være lavmælt.
// 15_loop kaller livOppdater(dt, t) hvert bilde og spør livPuls() om noe her trenger bilder når kartet står (da blir det livbilder).
import * as THREE from 'three';
import { SENERE, TILSTAND, registrer } from './tilstand.js';
import { DATA, Q0, cam, renderer } from './00_oppsett.js';
import { post } from './01_etterbehandling.js';
import { U_SOL } from './02_lys.js';
import { VAER } from './23_vaer.js';
import { waterMat } from './03_bakke-vann-grønt.js';
import { SOLGANG, STRAALER } from './solgang.js';
import { GEITER } from './geiter.js';   // geitene ved Krutthuset (PAG-1789): eget nett på lag LIV

// ---- skyskygger (steg 3): bare når været sier delvis skyet (MET partlycloudy), ikke ved klart eller helt overskyet ----
// Tegnes i sluttpasset (01 SKY_GLSL). Skyene går i høyden med omtrent halvannen gang bakkevinden; uten kjent vind 2 m/s fra sørvest.
// Toner inn og ut over 3 s når været skifter. ?skyer=0 av, ?skyer=1 på uansett vær (test). Krever trinn 1.
const SKY_Q = Q0.get('skyer');
const SKY = { s: 0, mal: 0 };
function skyerPaa(){ if(SKY_Q === '0' || TILSTAND.livTrinn < 1) return false; if(SKY_Q === '1') return true; return !!(VAER.naa && VAER.naa.navn === 'delvis'); }
// inntoningen går på klokka, ikke på bildetakten (dt er klippet til 0,1 s i 15_loop: en treg maskin tonet saktere, og to faner viste ulikt)
let skySist = 0;
function skyer(dt, t){
  const naa = performance.now(), sek = skySist ? (naa - skySist) / 1000 : 0; skySist = naa;
  SKY.mal = skyerPaa() ? 1 : 0;
  if(SKY.s !== SKY.mal) SKY.s = SKY.mal > SKY.s ? Math.min(SKY.mal, SKY.s + sek / 3) : Math.max(SKY.mal, SKY.s - sek / 3);
  const v = TILSTAND.vind, fart = v.fart > 0 ? v.fart * 1.5 : 2, mot = v.fart > 0 ? v.mot : [Math.SQRT1_2, -Math.SQRT1_2];
  const k = 0.0055 * fart * t;   // meter skyene har drevet, i støyens enhet; mønsteret flytter seg motsatt vei av forskyvningen
  post.settSky(SKY.s, -mot[0] * k, -mot[1] * k);
  // ved lav sol (solgang.js) blir gløttet gull og skyggen blå-fiolett, og gløttene strekkes langs sola til stråler over byen (steg 5)
  post.settGlott(GLOTT, SOLGANG.glott.lys, SOLGANG.glott.sky);
  const sv = post.blekkU().uSolV.value, sl = Math.hypot(sv.x, sv.z) || 1;
  post.settStraaler(STRAALER ? SOLGANG.lav : 0, sv.x / sl, sv.z / sl);
}
// solgløttet (SOT LIV 2 steg 1): styrken og fargene. ?glott=0..2 overstyrer styrken (måling). Fargene er skjermverdier som ganges inn:
// gløttet varmt og lyst (+16 % rødt), skyggen kjølig og mørkere (−20 % rødt, −6 % blått).
const GLOTT = Q0.get('glott') != null ? +Q0.get('glott') : 1.2;   // 1,2: lys/skygge 1,4 i lyshet (målt: 1,15 leses ikke, 1,32 leses, rapport/liv2)
// fargene: dagens gløtt er varmt og lyst (+16 % rødt), skyggen kjølig og mørkere (−20 % rødt, −6 % blått); solgang.js eier dem (SOLGANG.glott)


// ---- punktlaget over byen: røyk (steg 4) og fugler (steg 6) i ett nett, ett tegnekall ----
// Tegnes rett på lerretet etter sluttpasset (01 settOverlay), i fart og i ro likt. Hvert punkt er en flat tegnet form (røykdott eller
// fugl som slår med vingene) som regnes i skyggeleggeren fra tida; ingen tilstand per punkt i JS. Dybden sjekkes mot byens dybde i
// samme piksel, så et tak eller et tårn foran skjuler røyken. Type 0 = røyk, 1 = fugl.
const PUNKT_V = `attribute vec3 aBase; attribute vec3 aInfo; uniform float t, roeykS, fuglS, vindF; uniform vec2 vindV, res; varying float vType, vAlfa, vFase, vStr;
  void main(){ float typ=aInfo.x, fase=aInfo.y, ekstra=aInfo.z; vType=typ; vFase=fase; vec3 p; float str; float alfa;
    if(typ<0.5){ // røyk: stiger og driver med vinden, vokser og blekner over 9 s; fire dotter per pipe forskjøvet i tid
      float al=fract(t/6.+fase); float alder=al*6.;   // levetid 6 s
      vec2 drift=(vindF>0.?vindV*(0.25+0.22*min(vindF,14.)):vec2(0.3,-0.3))*alder*(0.4+0.6*al);   // bøyer av når den kommer opp i vinden
      p=aBase+vec3(drift.x, 0.75*alder*(1.-0.3*al), drift.y)+vec3(sin(t*0.7+fase*30.)*0.25*al,0.,cos(t*0.6+fase*20.)*0.25*al);
      str=0.5+2.2*al; alfa=roeykS*0.30*smoothstep(0.,0.06,al)*(1.-smoothstep(0.35,1.,al)); }
    else { // fugl: sirkler rundt et senter (aBase) med radius ekstra, i høyden, litt opp og ned
      float w=0.11+0.05*fract(fase*7.3), a=t*w+fase*6.2832; p=aBase+vec3(cos(a)*ekstra, 2.5*sin(t*0.3+fase*11.), sin(a)*ekstra*0.8);
      str=2.6; alfa=fuglS; }
    vec4 c=projectionMatrix*viewMatrix*vec4(p,1.); gl_Position=c;
    vec4 u=projectionMatrix*viewMatrix*vec4(p+vec3(0.,str,0.),1.), s=projectionMatrix*viewMatrix*vec4(p+vec3(str,0.,0.),1.);
    vec2 cc=c.xy/c.w; float px=max(length((u.xy/u.w-cc)*0.5*res), length((s.xy/s.w-cc)*0.5*res));
    gl_PointSize=clamp(px, typ<0.5?2.:9., typ<0.5?40.:22.); vStr=gl_PointSize; vAlfa=alfa*(c.w>0.?1.:0.); }`;
const PUNKT_F = `uniform sampler2D tDep; uniform vec2 res; uniform float t; varying float vType, vAlfa, vFase, vStr;
  void main(){ if(vAlfa<=0.002) discard;
    float dz=texture2D(tDep, gl_FragCoord.xy/res).x; if(dz<gl_FragCoord.z-0.00002) discard;   // noe i byen ligger foran
    vec2 q=gl_PointCoord*2.-1.;
    if(vType<0.5){ float r=length(q); if(r>1.) discard; float kropp=1.-smoothstep(0.55,1.,r); float kant=smoothstep(0.72,0.86,r)*(1.-smoothstep(0.9,1.,r));
      vec3 c=mix(vec3(0.90,0.89,0.86), vec3(0.42,0.40,0.38), kant*0.5); gl_FragColor=vec4(c, vAlfa*max(kropp,kant*0.6)); }
    else { // fugl: en tegnet V som slår med vingene (blekk)
      float slag=sin(t*7.+vFase*40.)*0.55; float x=abs(q.x), y=-q.y;
      float linje=abs(y-x*(0.25+slag));   // vingen: fra kroppen ut og opp/ned (V-en åpner og lukker seg)
      float b=max(1.7/vStr, 0.06); float v=(1.-smoothstep(b, b*1.8, linje))*step(x,0.9)*(1.-smoothstep(0.6,0.9,x)*0.5);
      if(v<0.05) discard; gl_FragColor=vec4(0.15,0.14,0.14, vAlfa*v*0.9); }
  }`;

// pipene (07: bygg.piper [x, y, z, vinkel, farge]; toppen av pipa står ca. 1,6 m over z). Sju dotter per pipe, så de henger sammen til en søyle.
const PIPER = (DATA.bygg || []).filter(b => b && b.piper && !b.fort && !b.skjul).flatMap(b => b.piper.map(q => [q[0], q[2] + 1.6, -q[1]]));
const ROEYK_N = 7;
// fugleflokkene (steg 6): sentrum [x, høyde, -y], radius og antall. Over vollene: midtpunktene i data/voller.json (polygon 8, sør, og 7, øst);
// over elva: midt mellom fergekaiene G og C (data/ferge.json 803) og på Byfergas vei vestover (805 «ut», [-150, 195]).
const FLOKKER = [[[35, 30, 179], 60, 6], [[252, 28, -165], 48, 5], [[5, 22, -326], 42, 5], [[-150, 20, -195], 55, 4]];
const FUGLER = FLOKKER.reduce((n, f) => n + f[2], 0);
const punktGeo = new THREE.BufferGeometry();
{ const n = PIPER.length * ROEYK_N + FUGLER, base = new Float32Array(n * 3), info = new Float32Array(n * 3);
  PIPER.forEach((p, i) => { for(let k = 0; k < ROEYK_N; k++){ const j = i * ROEYK_N + k; base.set(p, j * 3); info.set([0, k / ROEYK_N + ((i * 0.618) % 1) * 0.25, 0], j * 3); } });
  let j = PIPER.length * ROEYK_N; FLOKKER.forEach(([c, r, m], fi) => { for(let k = 0; k < m; k++, j++){ base.set(c, j * 3); info.set([1, fi * 0.37 + k * 0.045, r * (0.8 + 0.4 * ((k * 0.618) % 1))], j * 3); } });
  punktGeo.setAttribute('position', new THREE.BufferAttribute(base, 3)); punktGeo.setAttribute('aBase', new THREE.BufferAttribute(base, 3)); punktGeo.setAttribute('aInfo', new THREE.BufferAttribute(info, 3)); }
const punktMat = new THREE.ShaderMaterial({ vertexShader: PUNKT_V, fragmentShader: PUNKT_F, transparent: true, depthTest: false, depthWrite: false,
  uniforms: { t: { value: 0 }, roeykS: { value: 0 }, fuglS: { value: 0 }, vindF: { value: 0 }, vindV: { value: new THREE.Vector2() }, res: { value: new THREE.Vector2(2, 2) }, tDep: { value: null } } });
const punkter = new THREE.Points(punktGeo, punktMat); punkter.frustumCulled = false;
const punktScene = new THREE.Scene(); punktScene.add(punkter);

// ---- røyk (steg 4): under 5 °C (MET), ?roeyk=0 av, ?roeyk=1 på uansett. Krever trinn 2. Toner inn og ut over 3 s. ----
const ROEYK_Q = Q0.get('roeyk');
const ROEYK = { s: 0, mal: 0, piper: PIPER.length };
function roeykPaa(){ if(ROEYK_Q === '0' || TILSTAND.livTrinn < 2 || !PIPER.length) return false; if(ROEYK_Q === '1') return true; const v = VAER.naa; return !!(v && v.temp != null && v.temp < 5); }
let punktSist = 0;
function punktOppdater(t){
  const naa = performance.now(), sek = punktSist ? (naa - punktSist) / 1000 : 0; punktSist = naa;
  ROEYK.mal = roeykPaa() ? 1 : 0;
  if(ROEYK.s !== ROEYK.mal) ROEYK.s = ROEYK.mal > ROEYK.s ? Math.min(1, ROEYK.s + sek / 3) : Math.max(0, ROEYK.s - sek / 3);
  fugler(sek);
  const U = punktMat.uniforms, v = TILSTAND.vind; U.t.value = t; U.roeykS.value = ROEYK.s; U.vindF.value = v.fart; U.vindV.value.set(v.mot[0], v.mot[1]);
}
// ---- fugler (steg 6): små flokker som sirkler over vollene og elva, en tegnet V som slår med vingene. Bare i dagslys (natt fra 23_vaer
// demper dem). Krever trinn 2. ?fugler=0 av. Samme punktlag og samme tegnekall som røyken. ----
const FUGL_Q = Q0.get('fugler');
const FUGL = { s: 0, mal: 0, antall: FUGLER };
function fuglerPaa(){ return FUGL_Q !== '0' && TILSTAND.livTrinn >= 2; }
function fugler(sek){ FUGL.mal = fuglerPaa() ? 1 - Math.min(1, U_SOL.natt.value * 1.5) : 0;
  if(FUGL.s !== FUGL.mal) FUGL.s = FUGL.mal > FUGL.s ? Math.min(FUGL.mal, FUGL.s + sek / 3) : Math.max(FUGL.mal, FUGL.s - sek / 3);
  punktMat.uniforms.fuglS.value = FUGL.s; }
post.settOverlay({ scene: punktScene, aktiv: () => ROEYK.s > 0 || FUGL.s > 0,
  foer(dybde, w, h){ punktMat.uniforms.tDep.value = dybde; punktMat.uniforms.res.value.set(w, h); } });

// ---- kjølvann (steg 5): fergenes fart måles fra posisjonen (22 flytter dem), glattet over ~0,5 s, og gis til vannet (03 fergeW).
// Krever trinn 1. ?kjolvann=0 av. Bor i vannets eget stoff: ingen tegnekall, og masken (01) dekker det alt.
const KJOL_Q = Q0.get('kjolvann');
const KJOL = { forrige: [], fart: [], sist: 0 };
function kjolvann(){
  const paa = KJOL_Q !== '0' && TILSTAND.livTrinn >= 1; waterMat.uniforms.uKjol.value = paa ? 1 : 0; if(!paa || !SENERE.ferge) return;
  const naa = performance.now(), sek = KJOL.sist ? Math.min(0.5, (naa - KJOL.sist) / 1000) : 0; KJOL.sist = naa;
  SENERE.ferge.grupper.slice(0, 2).forEach((g, i) => { const W = waterMat.uniforms.fergeW.value[i], f = KJOL.forrige[i], v = KJOL.fart[i] || (KJOL.fart[i] = [0, 0]);
    if(!g.visible){ KJOL.forrige[i] = null; v[0] = v[1] = 0; W.set(0, 0, 0, 0); return; }
    if(f && sek > 0){ const k = 1 - Math.exp(-sek / 0.5); v[0] += ((g.position.x - f[0]) / sek - v[0]) * k; v[1] += ((g.position.z - f[1]) / sek - v[1]) * k; }
    if(Math.hypot(v[0], v[1]) > 15) v[0] = v[1] = 0;   // hopp (ferga satt på plass), ikke fart
    KJOL.forrige[i] = [g.position.x, g.position.z]; W.set(g.position.x, g.position.z, v[0], v[1]); });
}
function livOppdater(dt, t){ skyer(dt, t); punktOppdater(t); kjolvann(); GEITER.oppdater(); }
// trenger noe her nye bilder når kartet står?
function livPuls(){ return SKY.s > 0 || SKY.mal > 0 || ROEYK.s > 0 || ROEYK.mal > 0 || FUGL.s > 0 || FUGL.mal > 0 || GEITER.puls(); }
window.__liv = () => ({ trinn: TILSTAND.livTrinn, skyer: { ...SKY, paa: skyerPaa() }, roeyk: { ...ROEYK, paa: roeykPaa() }, fugler: { ...FUGL, paa: fuglerPaa() }, geiter: GEITER.info(), kjolvann: { paa: waterMat.uniforms.uKjol.value > 0, fart: KJOL.fart.map(v => +Math.hypot(v[0], v[1]).toFixed(2)) } });
// punktlagets program kompileres i oppvarmingen (15_loop), mot lerretet det tegnes til, så røyken ikke hakker første gang den kommer
function livVarm(){ renderer.setRenderTarget(null); renderer.compile(punktScene, cam); }
registrer({ livOppdater: () => livOppdater, livPuls: () => livPuls, livVarm: () => livVarm });
