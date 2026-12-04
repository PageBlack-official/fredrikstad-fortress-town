import * as THREE from 'three';
import { SENERE, TILSTAND, registrer } from './tilstand.js';
import { AZ0_GRADER, BERORING, DATA, PITCH0, Q0, SOL_FAST, STIL, Z_HJEM, cam, kam, map, renderer, scene, tilLngLat, tilModell, zoomFor } from './00_oppsett.js';
import { MAALT, post } from './01_etterbehandling.js';
import { GRAD, U_SKRAVUR, U_SOL, _sd, kobleSol, lysFraVenstre, oppdaterSol, setSol } from './02_lys.js';
import { KVAL, byttNivaaNaarStille, maalYtelse } from './kvalitet.js';
import { BK, bakke as maaltBakke, waterMat } from './03_bakke-vann-grønt.js';
import { city, kontaktMat, settHus } from './05_bygg.js';
import { buildings } from './06_kirka-bygget-etter-2017.js';
import { setCrowns } from './12_trær.js';
import { kameraFraKartet, vinkler } from './13_kart.js';
import { Q, START, clock, speil, speilStyrke } from './14_speilinger-i-vannet.js';
import { BEV, GLID, fingerNede, glid, hjulZoom, loft, myk, treghet } from './15_bevegelse.js';
import { LENKE, lenkeStart } from './15_lenke.js';
// ---- tegneløkka: MapLibre kaller lagets render() hvert bilde det tegner; vi ber om nye bilder når noe beveger seg ----
lysFraVenstre();
// byen tegner seg opp: høyden vokser kvartal for kvartal (sortert sørvest -> nordøst)
const order = buildings.map(g=>{const c=g.userData.b.r; return [g, c[0]+c[1]];}).sort((a,b)=>a[1]-b[1]);
order.forEach(([g],k)=>{ g.userData.delay = 1.1*k/order.length; g.scale.y=0.001; });
let vokst=false;   // husene og trærne har vokst ferdig
function vokse(t){
  let ferdig=true;
  buildings.forEach(g=>{ const k=THREE.MathUtils.clamp((t-g.userData.delay)/0.5,0,1); g.scale.y=Math.max(0.001, 1-Math.pow(1-k,3)); if(k<1) ferdig=false; husTil(g); });
  if(t<3.4){ setCrowns(t); ferdig=false; } else setCrowns(null);
  if(ferdig) vokst=true;
}
const INTRO=(DATA.ferge&&DATA.ferge.intro)||{};   // introens start (over elva, ferga i bildet) og varighet: data/ferge.json; ?introfra=0 gir den gamle (stille over START)
const INTRO_FRA = (INTRO.fra && Q0.get('introfra')!=='0') ? INTRO.fra : START;
const SPIN=+(Q0.get('spin')||INTRO.sekunder||3.4), VEKST_FART=1.8, Z0=0.82, EL0=52, SVEIP=110;
// kurvene (glid, glidUt) og alle varigheter står i 15_bevegelse.js
let anim=false, husBeveger=false, sisteTid=performance.now();
const hjemVisning=()=>({center: tilLngLat(START[0],START[1]), zoom: Z_HJEM, bearing: -AZ0_GRADER, pitch: PITCH0});
const HOME={target:new THREE.Vector3(START[0],0,-START[1])};

// intro: starter høyere og nærmere, og svinger 110° inn mot plakatvinkelen mens byen vokser opp
// Kranløftet (07.11, Claudes idé, valgt av Vegar): kameraet starter lavt over elva bak ferga og ser mot vollen; ett sammenhengende
// løft opp langs vollen, byen avsløres bak vollkanten mens husene vokser. Ingen klipp, ingen flare. data/ferge.json intro.kran:
// {mot: punktet kameraet ser mot (modell), faktor: zoomfaktor ved start, pitch, bearing}. ?kran=0 gir det forrige sveipet.
const KRAN = (INTRO.kran && Q0.get('kran')!=='0') ? INTRO.kran : null;
const REDUSERT = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
if(Q0.get('logg')) window.__logg=[];   // ?logg=1: hvert bilde fra første tegning logges (window.__logg), for maling av ekte førstegangs-intro (14.11)
function startIntro(){ window.__introStart=performance.now();
  if(REDUSERT){ hoppOver(true); return; }
  if(KRAN){ const m=KRAN.mot||INTRO_FRA; map.jumpTo({center: tilLngLat(m[0],m[1]), zoom: zoomFor(KRAN.faktor||2.4), bearing: KRAN.bearing!=null?KRAN.bearing:-(AZ0_GRADER+SVEIP), pitch: KRAN.pitch||72}); }
  else map.jumpTo({center: tilLngLat(INTRO_FRA[0],INTRO_FRA[1]), zoom: zoomFor(Z0), bearing: -(AZ0_GRADER+SVEIP), pitch: 90-EL0});
  introStartet=true; introKjort=true; SENERE.ferge.intro(SPIN*1000); visHopp(true);
  map.easeTo({...hjemVisning(), duration: SPIN*1000, easing: GLID ? (KRAN ? loft : glid) : (t=>1-Math.pow(1-t,4)), essential:true});
  map.once('moveend', ()=>{ visHopp(false); if(!TILSTAND.introDone){ TILSTAND.introDone=true; setTimeout(()=>document.getElementById('hint').style.opacity=1,300); setTimeout(()=>document.getElementById('hint').style.opacity=0,6000); } });
}
function overta(){ visHopp(false); if(TILSTAND.introDone) return; TILSTAND.introDone=true; map.stop(); }
// «Hopp over» (07.11): knappen står nede til høyre mens introen går. Hopper rett til hjemmevisningen med byen ferdig vokst og sola
// på plass. Redusert bevegelse (systeminnstillingen) gjør det samme uten kamerabevegelse, og byen toner inn på 0,9 s.
let hoppKnapp=null;
function visHopp(paa){
  if(paa && !hoppKnapp){ hoppKnapp=document.createElement('button'); hoppKnapp.id='hopp'; hoppKnapp.type='button'; hoppKnapp.textContent='Hopp over';
    hoppKnapp.onclick=e=>{ e.stopPropagation(); hoppOver(false); }; document.body.appendChild(hoppKnapp); }
  if(hoppKnapp) hoppKnapp.classList.toggle('synlig', !!paa);
}
function hoppOver(tone){
  map.stop(); visHopp(false); introStartet=true; introKjort=true; TILSTAND.introDone=true; vokst=true;
  buildings.forEach(g=>{ g.scale.y=1; husTil(g); }); setCrowns(null);
  if(!solVei.ferdig) solTil(1);
  map.jumpTo(hjemVisning());
  if(tone){ const c=map.getCanvasContainer(); c.style.opacity='0'; c.style.transition='opacity .9s ease'; requestAnimationFrame(()=>requestAnimationFrame(()=>{ c.style.opacity='1'; })); }
}
// introen om igjen (Vegar: «når man klikker på hele byen ønsker jeg at introen starter igjen»): samme løp som ved lasting,
// husene vokser opp, sola finner byen, ferga krysser. Kortet lukkes og huset slippes først (16_interaksjon kaller hit).
function introIgjen(){
  map.stop(); treghet.stopp(); hjulZoom.stopp();
  TILSTAND.introDone=false; introStartet=false; introKjort=false; vokst=false; tiltU=0; tiltAv.b0=null; tiltAv.s=0; TILSTAND.speilInn=0; TILSTAND.speilFrisk=false;
  clock.start();   // vokse() leser klokka fra null igjen
  buildings.forEach(g=>{ g.scale.y=0.001; g.position.y=fot0(g); husTil(g); });
  if(SOL_FAST && Q0.get('solintro')!=='0'){ solVei.ferdig=false; solVei.u=0; solStart(); }
  TILSTAND.skyggeSkitten=true;
  startIntro();
}
window.__introIgjen=introIgjen;
// ---- Sola finner byen (Vegar: «A») ----
// Introen starter overskyet: tegningens to toner, ingen kastskygger, litt kjøligere. Mens kameraet svinger inn, vandrer en solkant
// over byen fra solsiden (høye punkter først), kastskyggene vokser fram der kanten har passert, og sola synker fra 58° til de
// godkjente 42° , så skyggene blir lange idet kameraet lander. Lyset er bundet til kameraets vei (bearing), ikke til klokka
// (teknikk 12): stopper du introen, henter solkanten seg inn på 0,8 s. ?solintro=0 hopper over det hele.
const SOLINTRO = SOL_FAST && !Q0.get('sol') && Q0.get('solintro')!=='0' && !Q.get('skip') && !LENKE.hopp;   // ?solintro=0 gir den gamle introen med fast sol
const solVei={ v0:0, v1:0, u:0, ferdig:!SOLINTRO, tHent:0 };
function solStart(){
  // kanten vandrer langs solas horisontale retning: solsiden av byen først
  const ca=Math.cos(42*GRAD); U_SOL.dir.value.set(Math.sin(250*GRAD)*ca, 0, -Math.cos(250*GRAD)*ca).normalize();
  let lo=1e9, hi=-1e9; buildings.forEach(g=>{ const r=g.userData.b.r; const v=r[0]*U_SOL.dir.value.x+(-r[1])*U_SOL.dir.value.z; lo=Math.min(lo,v); hi=Math.max(hi,v); });
  solVei.v0=hi+U_SOL.bredde.value+40; solVei.v1=lo-U_SOL.bredde.value-40;   // fra «ingenting lyst» til «alt lyst», litt utenfor byen i begge ender
  U_SOL.ute.value=0; U_SOL.front.value=solVei.v0; setSol(250*GRAD, 58*GRAD);
}
function solTil(u){   // u 0..1 langs kameraets vei
  // kameraets u har alt glid-kurven i seg (80 % av svingen skjer på det midterste sekundet), så kanten følger u rett fram over hele veien;
  // en kurve til oppå gjorde at sola var over byen på 0,6 s (målt i Vegars Chrome)
  const k=THREE.MathUtils.clamp(u/0.97, 0, 1);
  U_SOL.front.value=solVei.v0+(solVei.v1-solVei.v0)*k;
  setSol(250*GRAD, (58-16*k)*GRAD);
  if(k>=1 && u>=0.999){ U_SOL.ute.value=1; U_SOL.front.value=-1e6; solVei.ferdig=true; }
}
// u = hvor langt kameraet har kommet langs introveien, lest av kartets bearing uansett hjemmevisning (AZ0 er 200/290 fra v33, ikke 40):
// avstanden fra startvinkelen, målt den korte veien rundt, delt på sveipet. Tidligere ble u regnet med fortegn fra plakatvinkelen
// og ble 1 fra første bilde i den nye hjemmevisningen, så sola stod ferdig hele introen (Vegar: «ingen effekt når jeg starter introen»).
function introU(){ const b0=-(AZ0_GRADER+SVEIP); let d=((map.getBearing()-b0)%360+540)%360-180; return THREE.MathUtils.clamp(Math.abs(d)/SVEIP,0,1); }
function solOppdater(dt){
  if(solVei.ferdig) return;
  if(!TILSTAND.introDone){ if(!introStartet) return; solVei.u=introU(); solTil(solVei.u); }
  else { solVei.u=Math.min(1, solVei.u+dt/0.8); solTil(solVei.u); if(solVei.u>=1) solTil(1); }   // introen ble avbrutt: hent inn resten
  TILSTAND.skyggeSkitten=true;
}
// miniatyr-uskarpheten i introen glir ut i takt med kameraet (samme kurve), i stedet for å hoppe fra 1 til 0 når introen er ferdig
// (Vegar: «ytterkantene er blury helt til introen er ferdig, og da blir alt skarpt samtidig»). Uten solintro: ut over de siste 40 %.
let tiltU=0;
// tiltU låses til maks først etter at introen har satt startvinkelen (introStartet): før det står kartet i hjemmevisningen og introU() er 1
let introStartet=false;
// avbrutt intro (oppdrag 15): før ble tiltU satt til 1 i bildet etter avbruddet, så uskarpheten forsvant på ett bilde (målt i
// flyt-test: hopp 0,78 i ett bilde). Nå tones den ut fra der den stod, på samme tid som lyset hentes inn (BEV.hentInn), med myk kurve.
const tiltAv={b0:null, s:0}; let introKjort=false;   // introKjort: introen har faktisk startet (ikke ?skip eller testkrokene)
function introTiltKurve(){ return 1-glid(THREE.MathUtils.clamp((tiltU-0.35)/0.55,0,1)); }
function tiltOppdater(dt){ if(!introStartet) return; if(!TILSTAND.introDone){ tiltU=Math.max(tiltU, introU()); return; }
  if(tiltAv.b0===null) tiltAv.b0 = (tiltU>=1 || !introKjort) ? 0 : introTiltKurve(); tiltAv.s=Math.min(1, tiltAv.s+dt/BEV.hentInn); }
function introTilt(){ if(!introStartet) return 1; if(!TILSTAND.introDone) return introTiltKurve(); return tiltAv.b0===null ? (introKjort ? introTiltKurve() : 0) : tiltAv.b0*(1-myk(tiltAv.s)); }
window.__solvei=()=>({u:solVei.u, front:U_SOL.front.value, ute:U_SOL.ute.value, ferdig:solVei.ferdig, tilt:introTilt()});
window.__introStill=u=>{ window.__vis(AZ0_GRADER+SVEIP*(1-u), Z0+(1-Z0)*u, INTRO_FRA[0]+(START[0]-INTRO_FRA[0])*u, INTRO_FRA[1]+(START[1]-INTRO_FRA[1])*u); window.__solTil(u); SENERE.ferge.til(u); };   // kamera + lys ved u langs introveien
window.__solTil=u=>{ if(solVei.v0===0) solStart(); solVei.ferdig=true; U_SOL.ute.value=0; solTil(u); if(u>=1){ U_SOL.ute.value=1; U_SOL.front.value=-1e6; } TILSTAND.skyggeSkitten=true; map.triggerRepaint(); };   // stillbilder av introlyset (verktoy/sol-intro-stills.mjs); u 0..1
map.on('movestart', e=>{ if(e.originalEvent) overta(); });

// husets løft og vekst: egne grupper (kirka, portbygg, bygg med deler) flyttes som objekter; alle andre ligger i de sammenslåtte nettene og styres per bygg via hus-teksturen (05_bygg)
function husTil(g){ if(!g.userData.spesiell) settHus(g.userData.i, g.position.y, g.scale.y); }
// egne grupper (kirka, hus med deler, porthus) står på bakken med gruppa: løftet regnes fra husfoten (07.11); de andre har foten i teksturen
function fot0(g){ return g.userData.spesiell ? (g.userData.fot||0) : 0; }
// tilstand per bilde: vekst, hus som løfter seg, sol/skygge, tegnekvalitet
const _sisteProj=new THREE.Matrix4();
function oppdater(){
  maalYtelse();
  const naa=performance.now(), dt=Math.min(0.1,(naa-sisteTid)/1000); sisteTid=naa;
  const t=Q.get('t')?+Q.get('t'):clock.getElapsedTime();
  waterMat.uniforms.t.value=t; waterMat.uniforms.solD.value.copy(_sd);
  if(SENERE.livOppdater) SENERE.livOppdater(dt, t);   // livet over byen (liv.js): skyskygger …
  if(!vokst) vokse(t*VEKST_FART+0.45);
  anim=map.isMoving();
  // løftet hus (valgt) og svakt løftet hus (pekeren over), uavhengig av bildefrekvens
  const kl=1-Math.exp(-dt*11);
  husBeveger=!vokst;
  // skyggekartet tegnes på nytt bare mens et hus flytter seg merkbart (over 2 cm per bilde); halen av glidningen synes ikke i skyggen
  buildings.forEach(g=>{ const ty=fot0(g)+(g.userData.lift?3:(g===SENERE.hover?0.9:0)); const dy=(ty-g.position.y)*kl; if(Math.abs(dy)>1e-3){ g.position.y+=dy; husTil(g); husBeveger=true; if(Math.abs(dy)>0.02) TILSTAND.skyggeSkitten=true; } });
  if(!TILSTAND.introDone) TILSTAND.skyggeSkitten=true;
  solOppdater(dt); tiltOppdater(dt);
  SENERE.ferge.til(TILSTAND.introDone ? null : (introStartet ? introU() : 0));   // byfergene: introens overfart, så sanntid (22_byferga)
  oppdaterSol();
  U_SKRAVUR.value = STIL.skravur ? kam.mpp*5*innerWidth/renderer.domElement.width*renderer.getPixelRatio() : 0;   // skravur: 5 skjermpunkter mellom strekene
  // én kvalitet: oppløsning, hjørneskygge og strek er de samme i fart og i ro (se 00_oppsett). «stille» styrer bare speilet i vannet.
  const kamFlytt = !_sisteProj.equals(cam.projectionMatrix); _sisteProj.copy(cam.projectionMatrix);
  if(kamFlytt || anim || !TILSTAND.introDone) TILSTAND.sistBeveg=naa;
  const stille = naa-TILSTAND.sistBeveg>300;
  post.settSkala(KVAL.skalaStille); post.setAO(KVAL.aoStille); post.setSS(KVAL.ssStille);
  // speilet : toner inn én gang etter introen og blir stående. I fart tegnes det på nytt høyst hvert BEV.speilMs ms; mellom gangene
  // flyttes det med kameraet (reflPV, 14/03). Før tonet det ut ved hver bevegelse og inn igjen 0,3 s etter stopp (synlig ny tegning).
  // uten vann i bildet tegnes ikke speilet (21_flyt: vannISyne); kommer vannet inn, tegnes det i samme bilde (nøkkelen er ny)
  if(TILSTAND.introDone){ TILSTAND.speilInn=Math.min(1,TILSTAND.speilInn+dt*2.8);
    if(!SENERE.vannISyne()) TILSTAND.speilFrisk=false;
    else if(stille){ speil.render(husBeveger || !TILSTAND.speilFrisk); TILSTAND.speilFrisk=true; }
    else { TILSTAND.speilFrisk=false; if(!fingerNede && naa-(speil.sist||0) >= BEV.speilMs*(KVAL.nivaa>=2?2:1)) speil.render(true); } }   // aldri et speilpass mens en finger er nede: det var støtene som hakket på telefonen; det forrige speilet følger kameraet imens
  byttNivaaNaarStille(stille, fingerNede);   // kvalitetstrinnet byttes bare når kartet står: midt i et dra kjentes det som at kartet «hentet seg inn»
  waterMat.uniforms.reflStyrke.value=speilStyrke()*TILSTAND.speilInn;
  TILSTAND.sistTegnet=naa; TILSTAND.fullTegnet=stille && !husBeveger;
  SENERE.dbgTegn(naa); SENERE.maalHud(naa);
}
// laget: kartet tegner byen gjennom dette. ?tegn=0 (bare flyt-test): kameraet og tilstanden oppdateres hvert bilde, men byen tegnes ikke,
// så kamerabanen kan måles bilde for bilde uten å vente på programvare-GPU-en
const TEGN = Q0.get('tegn')!=='0';
// ---- oppvarming før introen (13.11) ----
// Spor av introen (verktoy/intro_spor.mjs, minien): 1,6 s gikk med til å kompilere skyggeleggere midt i introen (three kompilerer et
// program første gang det tegnes: trærne, speilet, skyggekartet, husene i full høyde), og de bildene ble 0,5–0,6 s lange. Nå tegnes
// alt én gang før introen starter, mens lerretet ennå er usynlig: husene i full høyde, trærne, speilet og skyggekartet, mot de
// samme målene. Introen starter i bildet etter. ?varm=0 slår det av (A/B, verktoy/intro_maal.mjs).
let varmet = Q0.get('varm')==='0', venterIntro=false;
function oppvarming(){
  const sy=buildings.map(g=>g.scale.y); buildings.forEach(g=>{ g.scale.y=1; husTil(g); }); setCrowns(null);
  post.forvarm();
  TILSTAND.skyggeSkitten=true; oppdaterSol(); post.render();          // skyggekartet og alle pass tegnes én gang (programmene for dybde og skygge lages her)
  speil.render(true);                                                   // speilet: samme programmer, speilvendt, eget mål
  post.frys(LIV, livGrupper());                                // frysebildet og et livbilde: kopiene og livlaget (programmene finnes alt)
  livTrinn();                                                           // enheten måler livbildet og får sitt trinn (F4)
  if(SENERE.livVarm) SENERE.livVarm();                                  // livet over byen (liv.js): punktlagets program
  post.tin();
  buildings.forEach((g,i)=>{ g.scale.y=sy[i]; husTil(g); });
  if(!vokst) setCrowns(0);
  TILSTAND.skyggeSkitten=true;
}
// ---- fryst bybilde + livlag (SOT LIV 1, Vegar 19.11) ----
// Før ble hele byen tegnet på nytt for hvert bilde vannet beveget seg (puls: 10 bilder/s på berøring, 30 på maskin, i ro når vann synes).
// Nå: når kartet står (stille, ingen hus som flytter seg, intet skyggekart, ingen ferge i fart, ingen andre som har bedt om et bilde),
// fryses 3D-passets ferdige bilde (01: post.frys), og et livbilde tegner bare livlaget oppå det: nettene på lag LIV (vannet med
// kaiskummet, 03/08). I bevegelse tegnes alt som før. ?frys=0 slår det av (A/B, verktoy/liv_maal.mjs).
// Hvem som ber om et bilde avgjør hva slags bilde det blir: alle kall til map.triggerRepaint() (våre moduler og MapLibre selv) gjelder et
// fullt bilde. Bare pulsen ber om et livbilde, gjennom den uinnpakkede funksjonen. Da kan ingen modul endre byen uten at den tegnes helt.
const LIV=2, FRYS = Q0.get('frys')!=='0';
// det som beveger seg i livlaget og skjules i frysebildet: fergene (22) og geitene ved Krutthuset (geiter.js, PAG-1789)
const livGrupper=()=>SENERE.geiter ? SENERE.ferge.grupper.concat(SENERE.geiter.grupper) : SENERE.ferge.grupper;
const _tegnKart=map.triggerRepaint.bind(map);
TILSTAND.fullOnsket=true;
map.triggerRepaint=function(){ TILSTAND.fullOnsket=true; return _tegnKart(); };
// livlaget: alle nett med vannets stoff (03, 08), og fergene (22) med alt de har under seg
function livLag(){ let n=0; scene.traverse(o=>{ if(o.isMesh && o.material===waterMat){ o.layers.enable(LIV); n++; } });
  SENERE.ferge.grupper.forEach(g=>g.traverse(o=>o.layers.enable(LIV)));
  scene.traverse(o=>{ if(o.isLight) o.layers.enable(LIV); });   // lysene må med, ellers tegnes fergene uten sol og med et annet program
  return n; }
const _frysKam=new THREE.Matrix4(); const FRYS_INFO={vann:0, fulle:0, liv:0, frys:0};
window.__frys=()=>({paa:FRYS, frosset:post.frosset(), ...FRYS_INFO, pass3d:window.__pt.pass3d, livBilder:window.__pt.livBilder});
// står kartet, og er alt ferdig? Da kan bildet fryses, og senere bilder kan være livbilder (etter oppdater(), så sola og husene har tatt stilling)
function iRo(){ return FRYS && vokst && TILSTAND.introDone && !husBeveger && solVei.ferdig && !(tiltAv.b0>0 && tiltAv.s<1) && !SENERE.sun.shadow.needsUpdate
  && !map.isMoving() && performance.now()-TILSTAND.sistBeveg>300; }
function bareLiv(full){ return !full && post.frosset() && iRo() && _frysKam.equals(cam.projectionMatrix); }
// ---- livtrinnet (SOT LIV 1, F4): enheten måler seg selv i oppvarmingen ----
// Fem livbilder tegnes mot det frosne bildet (to til oppvarming, tre målt); etter hvert leses én piksel fra lerretet, så tida tar med
// alt GPU-en har igjen (gl.finish venter ikke på ANGLE/Metal). Beste av tre = livbildets pris her. Ganget med pulsens takt i ro
// (10/s på berøring, 30/s med mus) blir det andelen av hvert sekund GPU-en bruker på livet. Budsjettet følger pekeren, ikke modellen:
// berøring (batteri, i hånda, skal ikke bli varm) får trinn 2 (alt) til og med 20 %, 1 (noe liv) til og med 45 %; mus (på strøm) 2 til og
// med 50 %, 1 til og med 80 %; ellers 0 (bare vannet). Minien på 2560×1440 målte 20 ms × 30/s = 62 % (trinn 1), telefonprofilen der
// 7 ms × 10/s = 7 % (trinn 2). Ingen modell-liste, ingen brukeragent. ?liv=0|1|2 overstyrer. Står i ?d=1.
const LIV_TRINN={trinn:2, ms:null, andel:null, kilde:'ikke målt'};
function livTrinn(){ const g=renderer.getContext(), px=new Uint8Array(4), grp=livGrupper();
  const vent=()=>{ g.bindFramebuffer(g.READ_FRAMEBUFFER, null); g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px); renderer.resetState(); };
  const q=Q0.get('liv');
  if(post.frosset()){ post.renderLiv(LIV, grp); post.renderLiv(LIV, grp); vent();
    let best=1e9; for(let i=0;i<3;i++){ const t=performance.now(); post.renderLiv(LIV, grp); vent(); best=Math.min(best, performance.now()-t); }
    LIV_TRINN.ms=+best.toFixed(2); LIV_TRINN.andel=+(best*(BERORING?10:30)/1000).toFixed(3);
    const [g2,g1]=BERORING?[0.20,0.45]:[0.50,0.80]; LIV_TRINN.trinn = LIV_TRINN.andel<=g2 ? 2 : LIV_TRINN.andel<=g1 ? 1 : 0; LIV_TRINN.kilde='målt'; }
  if(q!=null && /^[012]$/.test(q)){ LIV_TRINN.trinn=+q; LIV_TRINN.kilde='?liv='+q; }
  TILSTAND.livTrinn=LIV_TRINN.trinn; }
window.__livTrinn=()=>({...LIV_TRINN});
const byLag={ id:'byen', type:'custom', renderingMode:'3d',
  onAdd(){ post.size(); speil.size(); },
  render(gl,args){ window.__vaareBilder++; const full=TILSTAND.fullOnsket; TILSTAND.fullOnsket=false;
    if(!varmet){ varmet=true; kameraFraKartet(args); renderer.resetState(); gl.depthRange(0,1); FRYS_INFO.vann=livLag(); oppvarming(); renderer.resetState();
      requestAnimationFrame(()=>{ if(venterIntro){ venterIntro=false; clock.start(); startIntro(); } map.triggerRepaint(); }); return; } const t0=performance.now(); window.__mellom=t0-(window.__slutt||t0); kameraFraKartet(args); renderer.resetState(); gl.depthRange(0,1); MAALT.speil=0; MAALT.skygge=0; oppdater(); MAALT.oppdater=performance.now()-t0-MAALT.speil;
    if(TEGN){ if(bareLiv(full)){ post.renderLiv(LIV, livGrupper()); FRYS_INFO.liv++; }
      else if(iRo()){ if(post.frys(LIV, livGrupper())){ _frysKam.copy(cam.projectionMatrix); FRYS_INFO.frys++; } else FRYS_INFO.fulle++; }   // kartet står: frys bildet for livbildene som kommer
      else { post.render(); FRYS_INFO.fulle++; } }
    window.__slutt=performance.now(); window.__ramme=window.__slutt-t0;
    if(window.__logg){ const pt=window.__pt||{}; window.__logg.push({t:t0, r:window.__ramme, o:MAALT.oppdater, sp:MAALT.speil, sk:MAALT.skygge, s:pt.scene, b:pt.blekk, f:pt.fxaa, kall:pt.kall, l:pt.liv}); } if(!TILSTAND._synlig){ TILSTAND._synlig=true; requestAnimationFrame(()=>map.getCanvas().style.opacity=1); } } };
// ber kartet tegne på nytt når noe beveger seg; i ro tegnes det 30 ganger i sekundet på maskin (Vegar: «refresh-raten»), 10 på telefon, når vann er i bildet (vannet lever), ellers ikke 
// også mens en avbrutt intro henter inn lys og uskarphet: før gikk det med 10 bilder/s når kartet stod, så uskarpheten
// tonet ut i trapper (flyt-test: samme verdi i 8 bilder, så et sprang på 0,33)
// Vannets puls ber om et livbilde (uinnpakket _tegnKart); alt annet ber om et fullt bilde. window.__livTving (bare måling): livbilde hvert rAF.
function puls(){ const naa=performance.now();
  if(!vokst || !TILSTAND.introDone || husBeveger || map.isMoving() || !solVei.ferdig || (tiltAv.b0>0 && tiltAv.s<1)) map.triggerRepaint();
  else if(window.__livTving || (SENERE.ferge.beveger() && naa-TILSTAND.sistTegnet>33) || (naa-TILSTAND.sistTegnet>(BERORING?100:33) && (SENERE.vannISyne() || (SENERE.livPuls && SENERE.livPuls())))) _tegnKart();   // ferga i fart er liv (FRYS av: et fullt bilde som før)
  requestAnimationFrame(puls); }
// teller kartets egne bilder mot våre: tegner kartet et bilde uten å kalle laget vårt, blir det et papirfarget blink
window.__klar=()=>vokst && TILSTAND.introDone && !map.isMoving();   // testene venter på dette i stedet for et fast antall sekunder (tomler_test)
window.__kartBilder=0; window.__vaareBilder=0; map.on('render', ()=>{ window.__kartBilder++; });
map.on('load', ()=>{
  map.addLayer(byLag);
  kobleSol(); if(SOLINTRO) solStart();
  if(Q.get('skip') || LENKE.hopp){ introStartet=true; TILSTAND.introDone=true; vokst=true; buildings.forEach(g=>{ g.scale.y=1; husTil(g); }); setCrowns(null); map.jumpTo({...hjemVisning(), bearing: Q.get('az')?-(+Q.get('az')):-AZ0_GRADER, zoom: Q.get('zoom')?zoomFor(+Q.get('zoom')):Z_HJEM}); lenkeStart(); }
  else if(varmet) startIntro(); else venterIntro=true;   // introen starter etter oppvarmingen (første bilde i laget)
  puls();
});
// testkroker (skjermbilder uten ny sidelasting)
window.__skjerm=(x,z)=>{ const v=new THREE.Vector3(x,0,z).project(cam); return [(v.x+1)/2*innerWidth, (1-v.y)/2*innerHeight]; };
window.__kam=()=>{ const v=vinkler(); let vs=null; if(SENERE.valgt){ const c=SENERE.husBoks(SENERE.valgt).getCenter(new THREE.Vector3()); vs=window.__skjerm(c.x,c.z); } return {x:kam.senter.x,z:kam.senter.z,zoom:kam.zoomfaktor,az:v.az,pol:v.pol,anim:map.isMoving(),valgt:vs,intro:!TILSTAND.introDone,t:clock.getElapsedTime(),oye:kam.oye.toArray(), naer:kam.naer, fjern:kam.fjern, fov:kam.fov, mpp:kam.mpp}; };
window.__vis=(az,zoom,tx,ty)=>{ introStartet=true; TILSTAND.introDone=true; vokst=true; buildings.forEach(g=>{ g.scale.y=1; husTil(g); }); setCrowns(null); map.jumpTo({center: tilLngLat(tx,ty), zoom: zoomFor(zoom), bearing: -az, pitch: PITCH0}); };

// Gatekamera (06.11, verktoy/gatekamera.mjs): kartet fra øyehøyde på et Street View-punkt. Bare for testverktøy; brukeren når det aldri.
// Street View-tallene går rett inn: heading = kompassretning, pitch 90 = vannrett, fov = loddrett synsvinkel. Bakken finnes med en stråle ned i scenen.
const _gateStraale=new THREE.Raycaster();
window.__gate=({lat,lon,heading,pitch=90,fov=75,oye=2.5})=>{
  introStartet=true; TILSTAND.introDone=true; vokst=true; buildings.forEach(g=>{ g.scale.y=1; husTil(g); }); setCrowns(null);
  const [x,y]=tilModell([lon,lat]);
  _gateStraale.set(new THREE.Vector3(x,400,-y), new THREE.Vector3(0,-1,0));
  const treff=_gateStraale.intersectObjects(scene.children,true).filter(t=>t.object.visible&&!t.object.isInstancedMesh);
  // bakken: målt bakke (07.11; under terrenget ligger grunnplata ved vannet, så laveste treff er ikke bakken lenger), ellers laveste treff
  const bakke=BK ? maaltBakke(x,y) : (treff.length?treff[treff.length-1].point.y:0);
  // Street View-lenkas fov (…,75y,…) er loddrett synsvinkel (målt 07.11: Voldgaten 9, samme husbredde i SV og her bare slik)
  const vfov=fov;
  map.setMaxBounds(null); map.setMinZoom(0); map.setMaxZoom(24); map.setMinPitch(0); map.setMaxPitch(110);   // uten grenser: et senterpunkt langt fram (nesten vannrett blikk) skal ikke flytte kameraet
  // synsvinkelen (07.11): kallet stod inne i kommentaren over siden 06.11, så gatekameraet tegnet med MapLibres faste 36,9° og ble smalere enn Street View
  if(map.setVerticalFieldOfView) map.setVerticalFieldOfView(vfov);
  map.jumpTo(map.calculateCameraOptionsFromCameraLngLatAltRotation({lng:lon,lat}, bakke+oye, heading, pitch));
  return {x,y,bakke,hoyde:bakke+oye,vfov,treff:treff.length};
};
window.__gateKamera=()=>{ const c=map.getCenter(); return [c.lng.toFixed(7),c.lat.toFixed(7),map.getZoom().toFixed(3),map.getPitch().toFixed(2),map.getBearing().toFixed(2)]; };
window.__gateHus=()=>DATA.bygg.map(b=>{ if(!b.p||b.skjul) return null; const n=b.p.length; const cx=b.p.reduce((a,q)=>a+q[0],0)/n, cy=b.p.reduce((a,q)=>a+q[1],0)/n;
  const s=map.project(tilLngLat(cx,cy)); return (s.x>=0&&s.x<=innerWidth&&s.y>=0&&s.y<=innerHeight)?{id:b.id,navn:b.navn||null,skjerm:[Math.round(s.x),Math.round(s.y)]}:null; }).filter(Boolean);
window.__kontakt=v=>{ kontaktMat.uniforms.styrke.value=v; map.triggerRepaint(); };   // regel 12: av/på i samme økt, samme kamera og skyggekart
window.__scene=()=>({scene, city});
// ---- testkrok __treff (01.12) ----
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

  window.__treffAlt = (x, y) => {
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
// ---- slutt testkrok ----
window.__speil=()=>({styrke:waterMat.uniforms.reflStyrke.value, maal:TILSTAND.introDone?speilStyrke():0, alder:performance.now()-(speil.sist||0), synlig:SENERE.vannISyne()});   // flyt-test: speilet i fart   // feilsøk: tell objekter i scenen (verktoy/tell.mjs)
window.__kval=()=>({skala:post.skala(), ao:KVAL.aoStille, ss:KVAL.ssStille, perfNivaa:KVAL.nivaa, stille:performance.now()-TILSTAND.sistBeveg>300, beveger:map.isMoving()});
window.__skjerm3=(x,y,z)=>{ const v=new THREE.Vector3(x,y,z).project(cam); return [(v.x+1)/2*innerWidth, (1-v.y)/2*innerHeight]; };
registrer({ introTilt: () => introTilt, overta: () => overta, vokst: () => vokst });   // brukes av tidligere moduler via SENERE (tilstand.js)

export { hjemVisning, introIgjen, overta };
