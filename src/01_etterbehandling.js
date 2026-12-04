import * as THREE from 'three';
import { FXAAShader } from 'three/addons/shaders/FXAAShader.js';
import { SENERE } from './tilstand.js';
import { BERORING, Q0, STIL, cam, gl2, kam, map, penselTex, renderer, scene } from './00_oppsett.js';
// måling per bilde (verktoy/flyt_maal.mjs, tast d): ms brukt på oppdater(), speilpasset og skyggekartet i dette bildet
const MAALT={oppdater:0, speil:0, skygge:0};
window.__pt={scene:0, blekk:0, fxaa:0, kall:0, tri:0, skygge:0, maal:false, minTex:false, liv:0, pass3d:0, livBilder:0};   // pass3d/livBilder: tellere for F2 (SOT LIV 1)
// window.__maal: true = gl.finish etter hvert pass (tast m); 'les' = les én piksel, så tida tar med alt GPU-en har igjen (programvare-GPU)
const _px1=new Uint8Array(4);
function maalVent(){ const m=window.__maal; if(!m) return; if(m!=='les'){ gl2.finish(); return; }
  const rb=gl2.getParameter(gl2.READ_FRAMEBUFFER_BINDING); gl2.bindFramebuffer(gl2.READ_FRAMEBUFFER,null); gl2.readPixels(0,0,1,1,gl2.RGBA,gl2.UNSIGNED_BYTE,_px1); gl2.bindFramebuffer(gl2.READ_FRAMEBUFFER,rb); }
{ const sr=renderer.shadowMap.render.bind(renderer.shadowMap); renderer.shadowMap.render=(l,s,c)=>{ if(!SENERE.sun.shadow.needsUpdate) return sr(l,s,c); const t=performance.now(); sr(l,s,c); maalVent(); MAALT.skygge+=performance.now()-t; }; }
// ---- lav sol og himmel (SOT LIV 2, Vegar 20.11: «Bygg det imponerende, slik som virkelig vakre soloppganer og solnedganger kan være») ----
// Lagt i streken (blekkpasset), ikke i 3D-passet: fargene skifter bare når sola har flyttet seg merkbart (solgang.js, sjelden), og da
// tegnes et fullt bilde. I livbildene står det som er regnet (blekkpasset kjøres bare i livmasken der), så ro koster ingenting ekstra.
// Verdiene settes av src/solgang.js; uG = 0 og uHS = 0 hopper over alt (dagbildet er tall for tall som før).
//   gyllen(): lyset ved lav sol. Normalen regnes fra dybden (to naboer); vegger som vender mot sola gløder (uGLys), flater som vender bort
//             kjøles mot blått og fiolett (uGSkygge), og alt ganges med himmellyset (uGAmb). Fargene er lineære.
//   himmel(): papiret rundt byen blir himmel, som en blank flate som speiler den: horisonten der blikket er flatt (kartet tiltet),
//             senit der det er bratt; sterkest mot sola (uSolV). Forløpet står i trinn, som tegnede flater. Skyer (uHSkyM) i et flatt lag
//             som tar farge nedenfra (uHSkyU), sterkest mot sola. Solstråler (uStr): vifte av lysbånd ut fra sola langs horisonten.
const SOLGANG_U={ uG:{value:0}, uGLys:{value:new THREE.Color(1,1,1)}, uGSkygge:{value:new THREE.Color(1,1,1)}, uGAmb:{value:new THREE.Color(1,1,1)}, uSolV:{value:new THREE.Vector3(0,1,0)}, camPos:{value:new THREE.Vector3()},
  uHS:{value:0}, uHSol:{value:new THREE.Color(1,1,1)}, uHMot:{value:new THREE.Color(1,1,1)}, uHSen:{value:new THREE.Color(1,1,1)}, uHSkyU:{value:new THREE.Color(1,1,1)}, uHSkyT:{value:new THREE.Color(1,1,1)}, uHSkyM:{value:0}, uStr:{value:0} };
const SOLGANG_GLSL=`uniform float uG, uHS, uHSkyM, uStr; uniform vec3 uGLys, uGSkygge, uGAmb, uSolV, camPos, uHSol, uHMot, uHSen, uHSkyU, uHSkyT;
      float hG(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
      float vnG(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hG(i),hG(i+vec2(1,0)),f.x),mix(hG(i+vec2(0,1)),hG(i+vec2(1,1)),f.x),f.y); }
      // forløp i trinn: n flater med myk kant, halvt blandet med det glatte forløpet (tegnet, ikke foto)
      float trinn(float x, float n){ float q=x*n; return mix(x, (floor(q)+smoothstep(0.80,1.,fract(q)))/n, 0.6); }
      vec3 himmel(vec3 dir){
        float e=clamp(-dir.y,0.,1.);                                  // speilet: 0 ved horisonten (kartet tiltet), 1 rett ned (senit)
        vec2 hz=normalize(dir.xz+vec2(1e-5)), sz=normalize(uSolV.xz+vec2(1e-5));
        float cs=dot(hz,sz);                                          // 1 mot sola, -1 bort fra den
        vec3 hor=mix(uHMot, uHSol, trinn(smoothstep(-0.7,1.,cs),5.));
        vec3 c=mix(hor, uHSen, trinn(pow(smoothstep(0.,0.80,e),0.75),6.));
        float glo=pow(max(cs,0.),7.)*(1.-smoothstep(0.,0.42,e));       // glorien rundt sola, lav og bred
        c=mix(c, uHSol*1.12, glo*0.65);
        if(uStr>0.){ float va=atan(hz.y,hz.x)-atan(sz.y,sz.x);         // solstråler: vifte ut fra sola, bånd i vinkelen
          float st=vnG(vec2(va*11.,1.7))*0.7+vnG(vec2(va*27.,5.3))*0.3;
          c=mix(c, uHSol*1.08, smoothstep(0.50,0.62,st)*pow(max(cs,0.),2.5)*(1.-smoothstep(0.,0.70,e))*uStr*0.42); }
        if(uHSkyM>0.){ vec2 sp=dir.xz/max(e,0.05)*0.55;              // skylaget: flatt, perspektiv mot horisonten
          float k=vnG(sp*vec2(0.55,1.4))*0.62+vnG(sp*vec2(1.3,3.1)+4.1)*0.38;
          float sky=smoothstep(1.-uHSkyM, 1.-uHSkyM+0.05, k);          // flat form, smal kant
          float under=smoothstep(1.-uHSkyM+0.02, 1.-uHSkyM+0.16, k);   // tykkere del: mer topp, mindre underside
          vec3 sc=mix(uHSkyU, uHSkyT, under*(0.85-0.5*max(cs,0.)));      // undersiden tar sola, sterkest mot sola
          c=mix(c, sc, sky*smoothstep(0.015,0.07,e)); }
        return c; }
      // gyllenF: faktoren lyset ganges med (col*F er det samme som før, mix(col, col*A, uG)). Regnes før streken og hjørneskyggen, så bare
      // én vec3 lever gjennom de store løkkene: koden inne i blekkpasset kostet ellers ~10 ms på 2560×1440 selv med uG = 0 (rapport/liv2).
      vec3 gyllenF(vec3 p0){
        // normalen fra to naboer i dybden (dFdx/dFdy ga null-normaler i dette passet på ANGLE/Metal, prøvd 20.11)
        vec2 ox=vec2(px,0.)/res, oy=vec2(0.,px)/res;
        vec4 a=invPV*vec4((vUv+ox)*2.-1., texture2D(tDep,vUv+ox).x*2.-1., 1.), b=invPV*vec4((vUv+oy)*2.-1., texture2D(tDep,vUv+oy).x*2.-1., 1.);
        vec3 n=cross(a.xyz/a.w-p0, b.xyz/b.w-p0); float nl=length(n); n=nl>1e-6 ? n/nl : vec3(0.,1.,0.); if(dot(n, camPos-p0)<0.) n=-n;
        float f=dot(n,uSolV);                                         // mot sola
        float vegg=1.-smoothstep(0.55,0.90,abs(n.y));                 // vegger, ikke tak og bakke
        float lys=smoothstep(-0.04,0.30,f);
        vec3 g=uGAmb*mix(uGSkygge, vec3(1.), lys);                    // skyggesiden kjøles
        g*=mix(vec3(1.), uGLys, lys*mix(0.45,1.,vegg));               // solsiden (og veggene mest) gløder
        return mix(vec3(1.), g, uG); }`;
// ---- etterbehandling: blekkstrek rundt alle former og skygge i hjørner, som i tegningen ----
const post=(()=>{
  let W=2, H=2, skala=1;
  // Ingen MSAA i 3D-passet (13.11, Vegar: «det lagger på telefonen, og introen lagger også på Mac-en»). Målt på minien med ekte
  // skjermkort (verktoy/fylle_maal.mjs): MSAA 4x på halvflyt var 38 % av bildetida på 2560×1440 (166 → 103 ms) og 31 % på telefonstørrelse
  // (68 → 47 ms). Bildet er det samme (verktoy/bilde_ab.mjs: 0,02 % av pikslene avviker mer enn 60/255, ingen synlig forskjell i
  // utsnittene): blekkstreken ligger over hver kant og FXAA tar resten. ?msaa=N gir N prøver (A/B). ?rt8=1: 8-bits sRGB-mål (ga bare 4 %).
  // 19.11: på telefon er det motsatt. Vegars iPhone (393x695, dpr 3), samme utsnitt over byen, samme rute (?d=1): uten MSAA
  // 13 bilder/s (70 ms mellom bildene), med ?msaa=2 38 bilder/s (25 ms). Regel: berøringsskjerm (BERORING, pointer: coarse) får
  // 2 prøver, maskin med mus beholder 0 som målt på minien. Mac med Apple-brikke er ikke målt. Ytelse målt på minien gjelder
  // ikke telefon: mål på telefonen (?maal=1, ?d=1). ?msaa=N overstyrer begge.
  const MSAA_Q=Q0.get('msaa'), RT8=Q0.get('rt8')==='1';
  const rt=new THREE.WebGLRenderTarget(2,2,{samples: MSAA_Q!=null ? +MSAA_Q : (BERORING ? 2 : 0), type: RT8 ? THREE.UnsignedByteType : THREE.HalfFloatType});
  if(RT8) rt.texture.colorSpace=THREE.SRGBColorSpace;   // SRGB8_ALPHA8: grafikkortet koder/dekoder, så mørke toner ikke får bånd i 8 bit
  rt.depthTexture=new THREE.DepthTexture(2,2); rt.depthTexture.type=THREE.UnsignedIntType;
  // minimum-dybden til streken: R32F i samme oppløsning som 3D-passet; uten flyttallsmål (svært gamle nettlesere) regnes den i streken som før
  const MIN_TEX=renderer.extensions.has('EXT_color_buffer_float') && !Q0.get('mintex0');
  const rtM=new THREE.WebGLRenderTarget(2,2,{type:THREE.FloatType, format:THREE.RedFormat, minFilter:THREE.NearestFilter, magFilter:THREE.NearestFilter, depthBuffer:false, generateMipmaps:false});
  const mM=new THREE.ShaderMaterial({ uniforms:{tDep:{value:rt.depthTexture}, res:{value:new THREE.Vector2(2,2)}},
    vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader:`uniform sampler2D tDep; uniform vec2 res; varying vec2 vUv;
      void main(){ float a=texture2D(tDep,vUv).x, b=texture2D(tDep,vUv+vec2(1.,0.)/res).x, c=texture2D(tDep,vUv+vec2(0.,1.)/res).x; gl_FragColor=vec4(min(a,min(b,c)),0.,0.,1.); }` });
  const qM=new THREE.Mesh(new THREE.PlaneGeometry(2,2),mM); qM.frustumCulled=false; const msc=new THREE.Scene(); msc.add(qM);
  const m=new THREE.ShaderMaterial({ defines: MIN_TEX ? {MIN_TEX:1} : {},
    uniforms:{uNatt:{value:0}, tMaske:{value:null}, uMaske:{value:0}, uRekt:{value:[0,1,2,3].map(()=>new THREE.Vector4(2,2,-1,-1))}, tMin:{value:rtM.texture}, tCol:{value:rt.texture}, tDep:{value:rt.depthTexture}, res:{value:new THREE.Vector2(2,2)}, mpp:{value:1}, span:{value:8000}, naer:{value:1}, fjern:{value:10000}, px:{value:1}, tilt:{value:0}, aoN:{value:14}, ssN:{value:1}, tid:{value:0}, sk:{value:1}, dpr:{value:1}, invPV:{value:new THREE.Matrix4()}, blekk:{value:new THREE.Color(0x24211f)}, tPensel:{value:penselTex}, uPensel:{value:STIL.pensel}, uKorn:{value:STIL.korn}, uVignett:{value:STIL.vignett}, uKurve:{value:STIL.kurve}, uSky:{value:STIL.sky}, uPunch:{value:Q0.get('punch')==='0'?0:+(Q0.get('punch')||1)}, uMetning:{value:+(Q0.get('metning')||0.93)}, ...SOLGANG_U},
    vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader:`uniform sampler2D tCol, tDep, tPensel, tMaske; uniform vec2 res; uniform float uMaske; uniform vec4 uRekt[4]; uniform float uKurve, uPunch, uMetning, uNatt; uniform float mpp, span, px, tilt, aoN, tid, sk, dpr, ssN, naer, fjern, uPensel, uKorn, uVignett, uSky; uniform mat4 invPV; uniform vec3 blekk;
 varying vec2 vUv;
      #ifdef SOLGANG
      ${SOLGANG_GLSL}
      #endif
      // dybde i meter langs synsretningen (perspektiv: dybdebufferet lineariseres med kartets nær/fjern-plan)
      float D(vec2 o){ float d=texture2D(tDep, vUv+o/res).x*2.-1.; return (2.*naer*fjern/(fjern+naer-d*(fjern-naer)))*span; }
      // dybde med lukking: hårfine sprekker mellom takflater (1 px) lukkes, så de ikke blir prikker i streken
      #ifdef MIN_TEX
      // minimum av pikselen og naboen til høyre og over er regnet i et eget pass (tMin, rå dybde): én oppslag i stedet for tre, samme tall
      uniform sampler2D tMin;
      float Dm(vec2 o){ float d=texture2D(tMin, vUv+o/res).x*2.-1.; return (2.*naer*fjern/(fjern+naer-d*(fjern-naer)))*span; }
      #else
      float Dm(vec2 o){ return min(D(o), min(D(o+vec2(1.,0.)), D(o+vec2(0.,1.)))); }
      #endif
      // strekstyrke ved en forskyvning (piksler): knekker (inner) og dybdesprang (silhuett)
      float strekVed(vec2 o, float s1, float s2, float mpp){
        float ec=Dm(o);
        float a1=Dm(o+vec2(-s1,0.)), b1=Dm(o+vec2(s1,0.)), c1=Dm(o+vec2(0.,s1)), d1=Dm(o+vec2(0.,-s1));
        float a2=Dm(o+vec2(-s2,0.)), b2=Dm(o+vec2(s2,0.)), c2=Dm(o+vec2(0.,s2)), d2=Dm(o+vec2(0.,-s2));
        float L1=max(abs(a1+b1-2.*ec), abs(c1+d1-2.*ec))/(mpp*s1);
        float L2=max(abs(a2+b2-2.*ec), abs(c2+d2-2.*ec))/(mpp*s2);
        return max(smoothstep(0.34,0.85,L1)*0.78, smoothstep(3.5,7.0,L2));
      }
      float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
      float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
      // filmkurve (teknikk 15): toppen bøyes av over KNE (230/255) mot TAK (241/255), alt under står urørt, så husfargene (fasit) ikke flytter seg.
      // Målet er satt i skjermverdier (99,9-persentilen i hjemmevisningen 222–243, ingen piksel over ca. 240), men dette passet skriver
      // lineært til et sRGB-mål (skjermkoden legges på av grafikkortet), så knekk og tak står her som lineære verdier: 230/255 → 0,787, 241/255 → 0,880.
      const float KNE=0.787, TAK=0.880;
      const float PUNCH_METNING=0.45, PUNCH_KONTRAST=0.18;
      vec3 kurve(vec3 c){ vec3 t=max(c-KNE,0.); vec3 b=KNE+(TAK-KNE)*(1.-exp(-t/(TAK-KNE))); return mix(c, b, step(KNE,c)*uKurve); }
      // punch (Vegar: «før» så mer imponerende ut): i skjermrom, etter fargekoden. Metningen løftes mest der den er svak
      // (vibrance), så fargetonen står og de dømte husfargene beholder kuløren; og en svak S-kurve gir kontrast rundt midten. Papiret rundt får ingenting.
      vec3 punch(vec3 c, float p){ if(p<=0.) return c; float l=dot(c,vec3(0.2126,0.7152,0.0722)); float mx=max(c.r,max(c.g,c.b)), mn=min(c.r,min(c.g,c.b));
        c=clamp(mix(vec3(l), c, 1.+p*PUNCH_METNING*(1.-(mx-mn))),0.,1.); return mix(c, c*c*(3.-2.*c), p*PUNCH_KONTRAST); }
      void main(){
        // livbilde (SOT LIV 1): bare pikslene nær livet regnes på nytt (vannet utvidet med strekens rekkevidde, og fergenes rektangler nå
        // og i forrige bilde). Resten av målet står som i frysebildet, så de forkastes før noe annet leses.
        if(uMaske>0.5){ bool inn=texture2D(tMaske,vUv).r>0.5;
          for(int i=0;i<4;i++){ vec4 r=uRekt[i]; inn=inn || (vUv.x>=r.x && vUv.y>=r.y && vUv.x<=r.z && vUv.y<=r.w); }
          if(!inn) discard; }
        vec3 col=texture2D(tCol,vUv).rgb;
        #ifdef SOLGANG
        // himmelen (SOT LIV 2 steg 3) regnes ett sted, her før løkkene: to innlinjede kopier gjorde blekkpasset tyngre selv der den ikke synes
        vec3 hC=vec3(0.); float hK=0.;
        if(uHS>0.){ float dz=texture2D(tDep,vUv).x; vec4 w=invPV*vec4(vUv*2.-1., dz*2.-1., 1.); vec2 xz=w.xz/w.w;
          if(dz>0.99999 || length((xz-vec2(10.,0.))*vec2(0.85,1.0))>380.){ hC=himmel(normalize(w.xyz/w.w-camPos)); hK=uHS; } }
        #endif
        // miniatyr-effekt: myk uskarphet øverst og nederst i bildet (sterkest i introen)
        float tb=tilt*smoothstep(0.16,0.5,abs(vUv.y-0.52));
        if(tb>0.01){ vec3 acc=col; float wsum=1.;
          for(int i=0;i<12;i++){ float a=float(i)*2.39996; float r=tb*7.*sqrt((float(i)+.5)/12.);
            acc+=texture2D(tCol, vUv+vec2(cos(a),sin(a))*r/res).rgb; wsum+=1.; }
          col=acc/wsum; }
        float zc=D(vec2(0.));
        if(texture2D(tDep,vUv).x>0.99999){
          #ifdef SOLGANG
          col=mix(col, hC, hK);   // himmelen i papiret (SOT LIV 2)
          #endif
          gl_FragColor=vec4(col,1.);   // bakgrunn (ingenting tegnet): dybden står på fjernplanet
          #include <colorspace_fragment>
          gl_FragColor.rgb=kurve(gl_FragColor.rgb);
          return; }
        // verdensposisjon for pikselen: støyen i streken forankres i byen, så den ikke kryper når kameraet beveger seg
        vec4 wp4=invPV*vec4(vUv*2.-1., texture2D(tDep,vUv).x*2.-1., 1.); vec2 wxz=wp4.xz/wp4.w;
        #ifdef SOLGANG
        vec3 gF=uG>0. ? gyllenF(wp4.xyz/wp4.w) : vec3(1.);   // lav sol (SOT LIV 2 steg 2), ganges inn etter hjørneskyggen
        #endif
        float zl=D(vec2(-px,0.)), zr=D(vec2(px,0.)), zu=D(vec2(0.,px)), zd=D(vec2(0.,-px));
        // ---- organisk blekkstrek ----
        // tykkelse etter zoom: tynn i oversikten, fyldigere tett på
        // strekbredden regnes i skjermpunkter (CSS-px), så den er lik på alle skjermer og i både rask og skarp tegning
        float mppC=mpp*sk/dpr;                              // meter per skjermpunkt
        float wi=clamp(0.22/mppC, 0.65, 1.5);               // tynn i oversikten, fyldigere tett på
        float s1=max(1.,floor(wi*dpr*sk*0.75+0.5)), s2=max(s1+1.,floor(wi*dpr*sk*1.2+0.5)); // hele piksler: ingen falske linjer på flat mark
        // lavfrekvent skjelving (bølgelengde ca. 40 px), som en tusj som ikke følger linjalen
        float fq=1./(40.*mpp);
        vec2 wob=vec2(vn(wxz*fq)-0.5, vn(wxz*fq+17.3)-0.5)*0.5*px*uPensel; // skjelving bare i stil c; stikkstreken (a/b) er rett
        float ec=Dm(wob);
        float a1=Dm(wob+vec2(-s1,0.)), b1=Dm(wob+vec2(s1,0.)), c1=Dm(wob+vec2(0.,s1)), d1=Dm(wob+vec2(0.,-s1));
        float a2=Dm(wob+vec2(-s2,0.)), b2=Dm(wob+vec2(s2,0.)), c2=Dm(wob+vec2(0.,s2)), d2=Dm(wob+vec2(0.,-s2));
        // sprekkpiksel: dypere enn alle naboene -> vis naboenes farge i stedet for det som ligger bak
        if(zc>min(min(zl,zr),min(zu,zd))+0.4 && zc>max(max(zl,zr),max(zu,zd))-0.05){
          col=0.25*(texture2D(tCol,vUv+vec2(px,0.)/res).rgb+texture2D(tCol,vUv-vec2(px,0.)/res).rgb+texture2D(tCol,vUv+vec2(0.,px)/res).rgb+texture2D(tCol,vUv-vec2(0.,px)/res).rgb); }
        // kantutjevnet strek: snitt av fire forskjøvne prøver (roterte rutenett), så skrå linjer blir glatte og ikke trappete
        float ink;
        if(ssN>1.5){ ink=0.25*(strekVed(wob+vec2(0.375,-0.125)*2.,s1,s2,mpp)+strekVed(wob+vec2(-0.125,-0.375)*2.,s1,s2,mpp)
                              +strekVed(wob+vec2(-0.375,0.125)*2.,s1,s2,mpp)+strekVed(wob+vec2(0.125,0.375)*2.,s1,s2,mpp)); ink=smoothstep(0.,0.85,ink); }
        else ink=strekVed(wob,s1,s2,mpp);
        // trykkvariasjon og små brudd langs streken
        // trykk og brudd fra penselpakken: teksturen leses i byens koordinater, så strøket står stille når kameraet går
        float pen=texture2D(tPensel, wxz*fq*0.55).r;
        float pen2=texture2D(tPensel, wxz*fq*1.7+vec2(0.37,0.61)).r;
        ink*=mix(1., 0.62+0.38*pen2, uPensel);
        float brudd=smoothstep(0.36,0.52, pen);
        ink*=mix(1., mix(0.10,1.,brudd), uPensel);
        // terrenget (alfa 0) får ikke strek i egne knekker, men kanten mot hus, trær og vann får strek
        float aC=texture2D(tCol,vUv).a;
        float aN=max(max(texture2D(tCol,vUv+(wob+vec2(s2,0.))/res).a,texture2D(tCol,vUv+(wob-vec2(s2,0.))/res).a),max(texture2D(tCol,vUv+(wob+vec2(0.,s2))/res).a,texture2D(tCol,vUv+(wob-vec2(0.,s2))/res).a));
        ink*=max(aC,aN);
        // strekfargen er en mørk versjon av flaten som ligger foran (som i tegningen), ikke ren svart
        vec3 cn=texture2D(tCol,vUv+wob/res).rgb; float zn=ec;
        if(a2<zn){ zn=a2; cn=texture2D(tCol,vUv+(wob+vec2(-s2,0.))/res).rgb; }
        if(b2<zn){ zn=b2; cn=texture2D(tCol,vUv+(wob+vec2(s2,0.))/res).rgb; }
        if(c2<zn){ zn=c2; cn=texture2D(tCol,vUv+(wob+vec2(0.,s2))/res).rgb; }
        if(d2<zn){ zn=d2; cn=texture2D(tCol,vUv+(wob+vec2(0.,-s2))/res).rgb; }
        vec3 blekkF=mix(blekk, cn*0.38, 0.65); // strekfarge nær flatens egen mørke tone: ingen svart halo
        // skygge i hjørner og der hus møter bakken (planbevisst, så flat bakke ikke mørkner)
        float gX=abs(zr-zc)<abs(zc-zl)? zr-zc : zc-zl; float gY=abs(zu-zc)<abs(zc-zd)? zu-zc : zc-zd;
        float R=clamp(2.4/mpp, 4., 48.); float ao=0.; float j=h(gl_FragCoord.xy)*6.2831;
        for(int i=0;i<14;i++){
          if(float(i)>=aoN) break;
          float a=float(i)*2.39996+j; float r=R*sqrt((float(i)+.5)/aoN);
          vec2 o=vec2(cos(a),sin(a))*r;
          float zs=D(o); float zp=zc+(gX*o.x+gY*o.y)/px;
          float dz=zp-zs;
          ao+=smoothstep(0.12,0.7,dz)*(1.-smoothstep(3.5,7.,dz));
        }
        ao/=max(aoN,1.);
        col*=mix(vec3(1.),vec3(0.60,0.645,0.76),ao*aC); // hjørneskygge i himmeltone, ikke grå
        #ifdef SOLGANG
        col*=gF;   // lav sol (SOT LIV 2 steg 2)
        #endif
        // skyskygger som driver sakte over byen
        vec2 cp=wxz*0.0035+vec2(tid*0.006,tid*0.0025);
        float sky=vn(cp)*0.6+vn(cp*2.3+3.1)*0.3+vn(cp*5.1-1.7)*0.1;
        col*=1.-0.09*smoothstep(0.52,0.78,sky)*uSky;
        col=mix(col, blekkF, ink*0.9*(1.-tb*0.8));
        // kartet toner ut i papiret rundt Gamlebyen, så kantene av kartdataene aldri synes
        float rr=length((wxz-vec2(10.,0.))*vec2(0.85,1.0));
        { vec3 pap=mix(vec3(0.925,0.915,0.885), vec3(0.030,0.036,0.060), uNatt/0.9); float pr=smoothstep(380.,600.,rr);
          #ifdef SOLGANG
          pap=mix(pap, hC, hK);   // himmelen i papiret rundt byen (SOT LIV 2 steg 3)
          #endif
          col=mix(col, pap, pr); }   // om kvelden (23_vaer) er papiret også mørkt
        // svak vignett, som papir under lampe
        vec2 vv=vUv-0.5; col*=1.-0.10*pow(clamp(length(vv)*1.35,0.,1.),2.2)*uVignett;
        // papirkorn
        col*=1.+(0.03*h(floor(gl_FragCoord.xy*0.5))-0.015)*uKorn;
        gl_FragColor=vec4(col,1.);
        #include <colorspace_fragment>
        gl_FragColor.rgb=punch(gl_FragColor.rgb, uPunch*(1.-smoothstep(380.,600.,rr)));
        // metning ned 7 % (Vegar: «litt glorete»): etter punchen, i skjermrom, bare på kartet (papiret rundt står). ?metning=1 gir urørt.
        { float lm=dot(gl_FragColor.rgb,vec3(0.2126,0.7152,0.0722)); gl_FragColor.rgb=mix(vec3(lm), gl_FragColor.rgb, uMetning*(1.-smoothstep(380.,600.,rr))+smoothstep(380.,600.,rr)); }
        gl_FragColor.rgb=kurve(gl_FragColor.rgb);
      }`
  });
  // ---- fryst bybilde (SOT LIV 1, 19.11): når kartet står, tas 3D-passets ferdige bilde (farge + dybde) vare på i rtFrys, uten livlagets
  // nett (fergene skjules i frysepasset). Et livbilde kopierer det frosne bildet til rtLiv, tegner bare livlaget (nett på lag LIV: vannet
  // med kaiskummet, fergene) oppå med dybdetest mot den frosne dybden, og kjører minimum-dybden, streken og FXAA som før. Kopien hvert
  // bilde gjør at ferga ikke etterlater spor. Begge målene er uten MSAA: et MSAA-mål forkastes etter oppløsningen (three r160
  // invalidateFramebuffer) og kan ikke tegnes videre på; derfor kopieres det oppløste bildet (blitFramebuffer, farge + dybde).
  const lagMaal=()=>{ const r=new THREE.WebGLRenderTarget(2,2,{samples:0, type: RT8 ? THREE.UnsignedByteType : THREE.HalfFloatType});
    if(RT8) r.texture.colorSpace=THREE.SRGBColorSpace; r.depthTexture=new THREE.DepthTexture(2,2); r.depthTexture.type=THREE.UnsignedIntType; return r; };
  const rtFrys=lagMaal(), rtLiv=lagMaal();
  // livmasken: 1 der vannet synes i det frosne bildet (vannets nett tegnet med en dybdesjekk mot den frosne dybden), utvidet med
  // MASKE_R piksler i to pass (største rekkevidde i streken: s2 <= 4 px + skjelving + fire prøver ~ 6 px). Lages én gang per frys.
  const MASKE_R=8;
  const lagMaske=()=>new THREE.WebGLRenderTarget(2,2,{type:THREE.UnsignedByteType, format:THREE.RedFormat, depthBuffer:false, generateMipmaps:false, minFilter:THREE.NearestFilter, magFilter:THREE.NearestFilter});
  const rtMa=lagMaske(), rtMb=lagMaske();
  const vannMaske=new THREE.ShaderMaterial({ uniforms:{tDep:{value:null}, res:{value:new THREE.Vector2(2,2)}},
    vertexShader:`void main(){ vec4 w=modelMatrix*vec4(position,1.); gl_Position=projectionMatrix*viewMatrix*w; }`,   // samme regning som vannets eget nett (03)
    fragmentShader:`uniform sampler2D tDep; uniform vec2 res; void main(){ float d=texture2D(tDep, gl_FragCoord.xy/res).x; if(abs(gl_FragCoord.z-d)>2e-5) discard; gl_FragColor=vec4(1.); }` });
  const utvid=new THREE.ShaderMaterial({ uniforms:{t:{value:null}, steg:{value:new THREE.Vector2(1,0)}},
    vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader:`uniform sampler2D t; uniform vec2 steg; varying vec2 vUv; void main(){ float v=0.; for(int i=-${MASKE_R};i<=${MASKE_R};i++) v=max(v, texture2D(t, vUv+steg*float(i)).r); gl_FragColor=vec4(v,0.,0.,1.); }` });
  const uq=new THREE.Mesh(new THREE.PlaneGeometry(2,2),utvid); uq.frustumCulled=false; const usc=new THREE.Scene(); usc.add(uq);
  // fergenes rektangler på skjermen (uv), med margin for streken; forrige bildes rektangler tegnes også på nytt (der ferga var)
  const _bx=new THREE.Box3(), _hj=new THREE.Vector3(), _cc=new THREE.Color(); let rektNaa=[], rektFor=[];
  function rektFor_(objs){ const ut=[]; for(const g of objs){ if(!g.visible) continue; _bx.setFromObject(g); if(_bx.isEmpty()) continue; let x0=2,y0=2,x1=-1,y1=-1;
    for(let i=0;i<8;i++){ _hj.set(i&1?_bx.max.x:_bx.min.x, i&2?_bx.max.y:_bx.min.y, i&4?_bx.max.z:_bx.min.z).project(cam); const u=_hj.x*0.5+0.5, v=_hj.y*0.5+0.5; x0=Math.min(x0,u); x1=Math.max(x1,u); y0=Math.min(y0,v); y1=Math.max(y1,v); }
    const mx=(MASKE_R+2)/Math.max(2,rtLiv.width), my=(MASKE_R+2)/Math.max(2,rtLiv.height); x0=Math.max(0,x0-mx); y0=Math.max(0,y0-my); x1=Math.min(1,x1+mx); y1=Math.min(1,y1+my);
    if(x1>x0 && y1>y0) ut.push([x0,y0,x1,y1]); } return ut; }
  const iPx=(r,t)=>[Math.floor(r[0]*t.width), Math.floor(r[1]*t.height), Math.ceil(r[2]*t.width), Math.ceil(r[3]*t.height)];
  // kopi av et utsnitt (farge + dybde), samme sted i begge målene
  function kopierRekt(fra, til, r){ const P=renderer.properties, a=P.get(fra).__webglFramebuffer, b=P.get(til).__webglFramebuffer; if(!a||!b) return;
    const [x0,y0,x1,y1]=iPx(r,fra); gl2.bindFramebuffer(gl2.READ_FRAMEBUFFER, a); gl2.bindFramebuffer(gl2.DRAW_FRAMEBUFFER, b);
    gl2.blitFramebuffer(x0,y0,x1,y1,x0,y0,x1,y1, gl2.COLOR_BUFFER_BIT|gl2.DEPTH_BUFFER_BIT, gl2.NEAREST); renderer.resetState(); }
  let frosset=false, overlay=null;   // overlay: {scene, aktiv(), foer(dybde, w, h)} fra liv.js
  function kopier(fra, til){ renderer.setRenderTarget(til);   // lager rammebufferet første gang
    const P=renderer.properties, a=P.get(fra).__webglFramebuffer, b=P.get(til).__webglFramebuffer; if(!a||!b) return false;
    gl2.bindFramebuffer(gl2.READ_FRAMEBUFFER, a); gl2.bindFramebuffer(gl2.DRAW_FRAMEBUFFER, b);
    gl2.blitFramebuffer(0,0,fra.width,fra.height,0,0,til.width,til.height, gl2.COLOR_BUFFER_BIT|gl2.DEPTH_BUFFER_BIT, gl2.NEAREST);
    renderer.resetState(); return true; }
  const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2),m); q.frustumCulled=false;
  // kantutjevning til slutt (FXAA): blekkstreken regnes fra dybden og får ellers trappetrinn
  const rtF=new THREE.WebGLRenderTarget(2,2); rtF.texture.colorSpace=THREE.SRGBColorSpace;
  // skyskygger (SOT LIV 1 steg 3): myke skygger som driver med vinden, lagt på i sluttpasset (FXAA), som kjøres over hele bildet i
  // hvert bilde uansett. Da koster de ingen tegnekall og ingen ny strek, og de er like i fart og i ro. Byens punkt finnes fra dybden.
  // Skyene er ~150–250 m store (xz*0.0055). Av (skyS 0) hoppes alt over. Den gamle STIL.sky i streken (01, uSky) står av og røres ikke.
  // SOT LIV 2 steg 1 (20.11, Vegar: «sollys spredt pga skyer som dekker her og der»): ikke bare mørklegging lenger, men lys og skygge.
  // Der sola slipper gjennom (gløttet) blir byen lysere og varmere, under skyene kjøligere og tydelig mørkere. Kanten er myk (ca. 30 m),
  // men smal nok til å leses på en telefon. glS = styrken (målt i rapport/liv2: under ca. 0,7 leses det ikke som sollys i telefonstørrelse).
  // gLysF / gSkyF: fargen gløttet og skyggen ganges med (liv.js: hvitt-varmt midt på dagen, gull ved lav sol).
  const SKY_GLSL=`uniform sampler2D tDepS; uniform mat4 invPVS; uniform float skyS, glS, strS; uniform vec2 skyO, strD; uniform vec3 gLysF, gSkyF;
    float hS(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
    float vnS(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hS(i),hS(i+vec2(1,0)),f.x),mix(hS(i+vec2(0,1)),hS(i+vec2(1,1)),f.x),f.y); }
    vec3 skygge(vec2 uv){ if(skyS<=0.) return vec3(1.); float dz=texture2D(tDepS,uv).x; if(dz>0.99999) return vec3(1.);
      vec4 w=invPVS*vec4(uv*2.-1., dz*2.-1., 1.); vec2 xz=w.xz/w.w; float rr=length((xz-vec2(10.,0.))*vec2(0.85,1.0));
      // solstråler (SOT LIV 2 steg 5): ved lav sol strekkes gløttene langs solas retning (strD), så lyset ligger i lange gater over byen
      if(strS>0.){ float al=dot(xz,strD); xz=xz-strD*al*(1.-1./(1.+3.5*strS)); }
      vec2 cp=xz*0.0055+skyO; float k=vnS(cp)*0.66+vnS(cp*2.3+3.1)*0.34;   // to oktaver: den tredje kostet ~1 ms på 3,7 MP og synes ikke i en myk skygge
      float s=skyS*(1.-smoothstep(380.,600.,rr));
      float sky=smoothstep(0.47-0.05*strS,0.55+0.05*strS,k);       // 1 under skyen, 0 i gløttet; ~45 % av byen ligger i gløtt. Strukket langs sola (stråler) blir kanten en lang rett linje: mykere da
      return mix(vec3(1.), mix(gLysF, gSkyF, sky), s*glS); }`;
  const fx=new THREE.ShaderMaterial({ uniforms:{ tDiffuse:{value:rtF.texture}, resolution:{value:new THREE.Vector2(0.5,0.5)}, tDepS:{value:null}, invPVS:{value:new THREE.Matrix4()}, skyS:{value:0}, glS:{value:1}, strS:{value:0}, strD:{value:new THREE.Vector2(1,0)}, skyO:{value:new THREE.Vector2()}, gLysF:{value:new THREE.Color(1.16,1.10,0.97)}, gSkyF:{value:new THREE.Color(0.80,0.83,0.94)} },
    vertexShader:`varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader:SKY_GLSL+FXAAShader.fragmentShader.replace(/\}\s*$/, '  #include <colorspace_fragment>\n  gl_FragColor.rgb=min(gl_FragColor.rgb*skygge(vUv), vec3(1.));\n}') });
  const fq=new THREE.Mesh(new THREE.PlaneGeometry(2,2),fx); fq.frustumCulled=false; const fs=new THREE.Scene(); fs.add(fq);
  const ps=new THREE.Scene(); ps.add(q); const pc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
  return {
    setAO(n){ m.uniforms.aoN.value=n; },
    msaa(n){ rt.samples=n; rt.dispose(); },   // kantutjevning i 3D-passet av/på (feilsøking: tast n)
    samples(){ return rt.samples; },
    setSS(n){ m.uniforms.ssN.value=n; },
    // three tegner til lerretet MapLibre eier; uten setSize står tegneflaten (viewport) på størrelsen lerretet hadde da kartet startet,
    // og et større vindu ble bare tegnet i hjørnet (Vegar 06.11: «kan ikke skalere vinduet»). setSize(…, false) rører ikke CSS-størrelsen.
    size(){ const w=renderer.domElement.width, h=renderer.domElement.height; W=w; H=h; renderer.setPixelRatio(1); renderer.setSize(w,h,false); SENERE.beregnSkala(); this.settSkala(skala,true); rtF.setSize(w,h); fx.uniforms.resolution.value.set(1/w,1/h); },
    settNatt(v){ m.uniforms.uNatt.value=v; },   // kvelden (23_vaer)
    settSkala(s,tving){ if(!tving && Math.abs(s-skala)<0.02) return; skala=s; const w=Math.max(2,Math.round(W*s)), h=Math.max(2,Math.round(H*s)); rt.setSize(w,h); rtFrys.setSize(w,h); rtLiv.setSize(w,h); rtMa.setSize(w,h); rtMb.setSize(w,h); vannMaske.uniforms.res.value.set(w,h); frosset=false; m.uniforms.res.value.set(w,h); rtM.setSize(w,h); mM.uniforms.res.value.set(w,h); try{ SENERE.waterMat.uniforms.res.value.set(w,h); }catch(_){} }, // vannet slår opp speilet i samme pikselrom som bildet det tegnes i
    skala(){ return skala; },
    // oppvarming (13.11, Vegar: «introen lagger på Mac-en»): spor av introen viste 1,6 s skyggeleggerkompilering midt i kamerabevegelsen
    // (onFirstUse + getProgramiv). Alle programmer kompileres her, mot de samme målene de skal tegne til (fargerommet i målet er en del
    // av programnøkkelen i three.js, så en kompilering mot lerretet ville blitt gjort om i første bilde). Kalles én gang fra 15_loop før introen.
    forvarm(){ renderer.setRenderTarget(rt); renderer.compile(scene,cam); if(MIN_TEX){ renderer.setRenderTarget(rtM); renderer.compile(msc,pc); }
      renderer.setRenderTarget(rtF); renderer.compile(ps,pc); renderer.setRenderTarget(null); renderer.compile(fs,pc); },
    // fullt bilde: 3D-passet tegner hele byen i rt; streken og FXAA leser derfra
    render(){ this._uni(); this._kilde(rt);
      const fin=maalVent, skyggeNaa=SENERE.sun.shadow.needsUpdate;
      const _t0=performance.now(); renderer.setRenderTarget(rt); renderer.render(scene,cam); const kall=renderer.info.render.calls, tri=renderer.info.render.triangles; fin(); const _t1=performance.now();
      if(MIN_TEX){ renderer.setRenderTarget(rtM); renderer.render(msc,pc); }
      frosset=false; window.__pt.pass3d++;
      this._etter(_t0,_t1,kall,tri,skyggeNaa?1:0,0); },
    // frysebildet: ett 3D-pass uten nettene i `skjul` (fergene), kopiert til rtFrys og rtLiv, livmasken, så livlaget oppå (renderLiv) med
    // streken over hele bildet. Kalles i første bilde etter at kartet har stått i 300 ms.
    frys(lag, skjul){ const vis=skjul.map(o=>o.visible); skjul.forEach(o=>{ o.visible=false; });
      const _t0=performance.now(); renderer.setRenderTarget(rt); renderer.render(scene,cam); window.__pt.pass3d++; const kall=renderer.info.render.calls; maalVent();
      frosset=kopier(rt, rtFrys) && kopier(rt, rtLiv);
      if(frosset){   // masken: vannets nett (lag LIV, fergene er skjult) med overstyrt stoff mot den frosne dybden, så utvidet
        const bg=scene.background; scene.background=null; const au=renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate=false;
        vannMaske.uniforms.tDep.value=rtFrys.depthTexture; scene.overrideMaterial=vannMaske; cam.layers.set(lag);
        renderer.getClearColor(_cc); const ca=renderer.getClearAlpha(); renderer.setRenderTarget(rtMa); renderer.setClearColor(0x000000,0); renderer.clear(); renderer.render(scene,cam); renderer.setClearColor(_cc,ca);
        cam.layers.set(0); scene.overrideMaterial=null; scene.background=bg; renderer.shadowMap.autoUpdate=au;
        utvid.uniforms.t.value=rtMa.texture; utvid.uniforms.steg.value.set(1/rtMa.width,0); renderer.setRenderTarget(rtMb); renderer.render(usc,pc);
        utvid.uniforms.t.value=rtMb.texture; utvid.uniforms.steg.value.set(0,1/rtMa.height); renderer.setRenderTarget(rtMa); renderer.render(usc,pc);
        m.uniforms.tMaske.value=rtMa.texture; }
      skjul.forEach((o,i)=>{ o.visible=vis[i]; });
      renderer.setRenderTarget(null);
      if(!frosset){ this.render(); return false; }
      rektFor=[]; this.renderLiv(lag, skjul, true, kall, _t0); return true; },
    frosset(){ return frosset; },
    tin(){ frosset=false; },
    // livbilde: bare nettene på lag `lag` tegnes oppå rtLiv (ingen tømming, ingen bakgrunn, intet skyggekart). Vannet ligger på samme
    // dybde hver gang og skrives helt over; der ferga var i forrige bilde, hentes det frosne bildet tilbake først (kopierRekt). Minimum-
    // dybden regnes bare i fergenes rektangler (vannet endrer ikke dybden), streken bare i masken og rektanglene, FXAA over alt.
    renderLiv(lag, liv, helt=false, kallFrys=0, t0=0){ this._uni(); this._kilde(rtLiv);
      const _t0=t0||performance.now();
      rektNaa=rektFor_(liv); const rekt=rektFor.concat(rektNaa).filter((r,i,A)=>A.findIndex(q=>q[0]===r[0]&&q[1]===r[1]&&q[2]===r[2]&&q[3]===r[3])===i);   // et rektangel som står stille (geitenes beite, PAG-1789) tar bare én av de fire plassene i streken
      if(!helt) for(const r of rekt) kopierRekt(rtFrys, rtLiv, r);
      const bg=scene.background, ac=renderer.autoClear, au=renderer.shadowMap.autoUpdate;
      scene.background=null; renderer.autoClear=false; renderer.shadowMap.autoUpdate=false; cam.layers.set(lag);
      renderer.setRenderTarget(rtLiv); renderer.render(scene,cam); const kall=renderer.info.render.calls, tri=renderer.info.render.triangles;
      cam.layers.set(0); scene.background=bg; renderer.shadowMap.autoUpdate=au;
      if(MIN_TEX && (helt || rekt.length)){ if(!helt){ let x0=1,y0=1,x1=0,y1=0; for(const r of rekt){ x0=Math.min(x0,r[0]); y0=Math.min(y0,r[1]); x1=Math.max(x1,r[2]); y1=Math.max(y1,r[3]); }
          const [a0,b0,a1,b1]=iPx([x0,y0,x1,y1],rtM); rtM.scissor.set(a0,b0,a1-a0,b1-b0); rtM.scissorTest=true; }
        renderer.setRenderTarget(rtM); renderer.render(msc,pc); rtM.scissorTest=false; }
      maalVent(); const _t1=performance.now();
      // streken: i frysebildet over alt (rtF tømmes), ellers bare i masken og rektanglene oppå det som står i rtF
      const U=m.uniforms; U.uMaske.value=helt?0:1; for(let i=0;i<4;i++){ const r=rekt[i]; if(r) U.uRekt.value[i].set(r[0],r[1],r[2],r[3]); else U.uRekt.value[i].set(2,2,-1,-1); }
      renderer.autoClear=helt; rektFor=rektNaa;
      window.__pt.livBilder++;
      this._etter(_t0,_t1,kall+kallFrys,tri,0,1); renderer.autoClear=ac; U.uMaske.value=0; },
    // hvilket mål streken (og minimum-dybden) leser fra
    _kilde(r){ m.uniforms.tCol.value=r.texture; m.uniforms.tDep.value=r.depthTexture; mM.uniforms.tDep.value=r.depthTexture; fx.uniforms.tDepS.value=r.depthTexture; },
    // skyskyggene (liv.js): styrke 0..1 og forskyvning i støyen (driver med vinden)
    settOverlay(o){ overlay=o; },
    settSky(styrke, ox, oy){ fx.uniforms.skyS.value=styrke; fx.uniforms.skyO.value.set(ox,oy); },
    // gløttet (SOT LIV 2): styrke og fargene for lys- og skyggefeltet
    blekkU(){ return m.uniforms; },   // lav sol og himmel (solgang.js)
    settStraaler(s, dx, dz){ fx.uniforms.strS.value=s; fx.uniforms.strD.value.set(dx,dz); },
    settGlott(styrke, lys, skygge){ const u=fx.uniforms; u.glS.value=styrke; u.gLysF.value.copy(lys); u.gSkyF.value.copy(skygge); },
    fx(){ return fx; },
    _uni(){ const u=m.uniforms; u.mpp.value=kam.mpp*innerWidth/u.res.value.x; u.span.value=kam.mpp; u.naer.value=kam.naer; u.fjern.value=kam.fjern; u.px.value=Math.max(1.,renderer.getPixelRatio()*skala*0.9); u.sk.value=skala; u.dpr.value=renderer.getPixelRatio(); u.tid.value=performance.now()/1000; u.invPV.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse).invert(); u.tilt.value=SENERE.introTilt(); fx.uniforms.invPVS.value.copy(u.invPV.value); u.camPos.value.copy(cam.position);
      // lav sol og himmel kompileres bare inn når de trengs (uG/uHS > 0): koden alene gjorde blekkpasset ~25 % tregere på 2560×1440 også
      // midt på dagen (rapport/liv2, F1). Skiftet skjer når sola krysser +14° (himmelen kommer inn), om lag to ganger i døgnet.
      const sg=u.uG.value>0 || u.uHS.value>0; if(!!m.defines.SOLGANG!==sg){ if(sg) m.defines.SOLGANG=1; else delete m.defines.SOLGANG; m.needsUpdate=true; } },   // miniatyr-uskarphet bare i introen
    _etter(_t0,_t1,kall,tri,skygge,liv){ const fin=maalVent;
      renderer.setRenderTarget(rtF); renderer.render(ps,pc); fin(); const _t2=performance.now();
      renderer.setRenderTarget(null); renderer.render(fs,pc);
      // livet over byen (liv.js: røyk, fugler): tegnes rett på lerretet etter sluttpasset, med dybdesjekk mot byens dybde i skyggeleggeren
      if(overlay && overlay.aktiv()){ const ac=renderer.autoClear; renderer.autoClear=false; overlay.foer(m.uniforms.tDep.value, renderer.domElement.width, renderer.domElement.height); renderer.render(overlay.scene, cam); renderer.autoClear=ac; window.__pt.overlayKall=renderer.info.render.calls; } else window.__pt.overlayKall=0;
      fin(); const _t3=performance.now();
      const P=window.__pt; P.scene=_t1-_t0; P.blekk=_t2-_t1; P.fxaa=_t3-_t2; P.kall=kall+P.overlayKall; P.tri=tri; P.skygge=skygge; P.maal=!!window.__maal; P.minTex=MIN_TEX; P.liv=liv; }   // samme objekt hvert bilde
  };
})();

// koordinater: x = øst, z = -nord
const V = (p)=> new THREE.Vector2(p[0], p[1]);
// lerretet har endret størrelse: målene til etterbehandlingen følger (fra 00, der post ennå ikke fantes)
function fit(){ post.size(); }
map.on('resize',fit);

export { MAALT, V, maalVent, post };
