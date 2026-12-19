import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { DATA, Q0, TEKSTUR } from './00_oppsett.js';
import { V } from './01_etterbehandling.js';
import { GL_SOL_F, GL_SOL_V, glSolVMain } from './02_lys.js';
import { BK, bakke, bakkeFot, polyShape } from './03_bakke-vann-grønt.js';
import { GL_HUS_V, KONTAKT_BREDDE, KONTAKT_Y, U_HUS, biterAv, city, flatGruppe, fotBaand, husDybde, kontaktMat, mat, matA, settFot } from './05_bygg.js';
import { buildings, bygKirke } from './06_kirka-bygget-etter-2017.js';
import { plenMat } from './04_brostein-i-hele-gamlebyen.js';
// ---- vinduer, dører og porter: plassering og størrelse fra Vegars kvartaltegninger (etter/42_fasader.py); alt tegnes her ----
const TAK_UT=(new URLSearchParams(location.search).get('utstikk')==='0') ? 0 : 0.35;   // takutstikk i meter (19.12.2026)
const VIND_GEO=new THREE.PlaneGeometry(1,1); VIND_GEO.translate(0,0,0);
// Fargepaletten for dører og karmer (07.11, gatevandringen): husets dor_farge/karm_farge og elementets egen farge (13. plass).
const PAL=[], PAL_IX={};   // 09.11: var vec3 uPal[64] og mistet farge nr. 65+ (229 distinkte dør/karm/element-farger) -> dørfarger falt til brun standard. Nå flyttekstur: ingen grense, ingen uniform-budsjett (trygt på alle GPU-er).
function palIx(hex){ if(!hex || typeof hex!=='string') return 0; const k=hex.toLowerCase(); if(PAL_IX[k]!==undefined) return PAL_IX[k];
  const c=new THREE.Color(k); PAL.push(c); return (PAL_IX[k]=PAL.length); }
(DATA.bygg||[]).forEach(b=>{ palIx(b.dor_farge); palIx(b.karm_farge); (b.vind||[]).forEach(v=>{ palIx(v[12]); if((v[11]===19 || v[11]===11) && v[13]) palIx(v[13]); }); });   // v[13]: fyllingenes farge (fyllingsport, ant 19, PAG-1898)
const PAL_N=Math.max(1, PAL.length), palData=new Float32Array(PAL_N*4);
PAL.forEach((c,i)=>{ palData[i*4]=c.r; palData[i*4+1]=c.g; palData[i*4+2]=c.b; palData[i*4+3]=1.; });
const palTex=new THREE.DataTexture(palData, PAL_N, 1, THREE.RGBAFormat, THREE.FloatType);
palTex.minFilter=palTex.magFilter=THREE.NearestFilter; palTex.needsUpdate=true;
const vindMat=new THREE.ShaderMaterial({
  lights:true,
  uniforms:Object.assign({tHus:U_HUS, uPalTex:{value:palTex}, uPalN:{value:PAL_N}}, THREE.UniformsUtils.clone(THREE.UniformsLib.lights)),
  vertexShader:GL_SOL_V+GL_HUS_V+`attribute vec4 aInfo; attribute vec3 aNorm; varying vec2 vUv; varying vec4 vInfo; varying vec2 vSz; varying vec3 vN; varying float vPaa;
    void main(){ vUv=uv; vInfo=aInfo; vSz=vec2(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz));
      vPaa=step(0.34, fract(sin(dot(floor(instanceMatrix[3].xz*2.)+floor(instanceMatrix[3].y*2.), vec2(12.9898,78.233)))*43758.5453));   // nattlys per vindu (helt lyst/helt mørkt), ikke per rutenett-piksel (PAG-1496)
      vN=normalize(mat3(modelMatrix)*aNorm);
      vec4 wp=modelMatrix*vec4(husPos((instanceMatrix*vec4(position,1.)).xyz),1.);
      gl_Position=projectionMatrix*viewMatrix*wp;`+glSolVMain('wp','vN')+`}`,
  fragmentShader:GL_SOL_F+`uniform sampler2D uPalTex; uniform float uPalN; varying vec2 vUv; varying vec4 vInfo; varying vec2 vSz; varying vec3 vN; varying float vPaa;
    void main(){
      float typ=vInfo.x, bue=vInfo.y, spross=vInfo.z;
      vec2 m=vUv*vSz;
      float d=dot(normalize(mat3(viewMatrix)*vN),solRetning());   // kamerarom som husene 
      float lit=d>-0.12 ? smoothstep(-0.12,0.52,d)*skyggeMask() : 0.;
      vec3 sf=mix(vec3(1.),solFarge(),0.6*solHer(vWq));
      // buet topp: port (typ 2, ikke ant 9 = rett overkant), rundbuevindu (typ 0, bue 1; Tøihuset) og buet åpning i vegg/sokkel (typ 1, bue 1, ant 7/8: husark PAG-1724)
      bool rund=(typ>1.5 && typ<2.5 && spross<8.5) || (typ<0.5 && bue>0.5 && bue<1.5) || (typ>0.5 && typ<1.5 && bue>0.5 && bue<1.5 && spross>6.5 && spross<8.5)
        || (typ<0.5 && bue>4.5 && bue<5.5) || (typ>0.5 && typ<2.5 && bue>0.5 && bue<1.5 && spross>13.5 && spross<18.5 && abs(spross-17.)>0.5);   // PAG-1756: rundbue med strålende sprosser, port, glassdør, tettet bue, luke
      if(typ>2.5){ vec2 q=(m-vSz*0.5)/(vSz*0.5); if(dot(q,q)>1.) discard; }   // oksøye (typ 3): rundt, ovalt når bredde og høyde er ulike (husark PAG-1724)
      else if(rund){ float r=vSz.x*0.5; float cy=vSz.y-r; if(m.y>cy && length(vec2(m.x-r,m.y-cy))>r) discard; }   // buet topp: port (typ 2) og rundbuevindu (typ 0, bue 1; Tøihuset)
      else if(typ<0.5 && bue>1.5 && bue<2.5){ float st=min(vSz.y*0.3,vSz.x*0.25), R=(vSz.x*vSz.x*0.25+st*st)/(2.*st); if(m.y>vSz.y-st && length(vec2(m.x-vSz.x*0.5,m.y-(vSz.y-R)))>R) discard; }   // segmentbue (bue 2): kjellervinduene i Kasernens sokkel (Metropolis-fotoet av døra)
      float fw=max(fwidth(m.x),fwidth(m.y));
      float kant=min(min(m.x,vSz.x-m.x),min(m.y,vSz.y-m.y));
      if(typ>2.5) kant=(1.-length((m-vSz*0.5)/(vSz*0.5)))*min(vSz.x,vSz.y)*0.5;
      else if(rund){ float r=vSz.x*0.5; float cy=vSz.y-r; if(m.y>cy) kant=min(kant, r-length(vec2(m.x-r,m.y-cy))); }
      else if(typ<0.5 && bue>1.5 && bue<2.5){ float st=min(vSz.y*0.3,vSz.x*0.25), R=(vSz.x*vSz.x*0.25+st*st)/(2.*st); if(m.y>vSz.y-st) kant=min(kant, R-length(vec2(m.x-vSz.x*0.5,m.y-(vSz.y-R)))); }
      vec3 hvit=mix(vec3(0.70,0.70,0.70)*KALD, vec3(0.96,0.94,0.90)*sf, lit);
      vec3 glas=mix(vec3(0.19,0.21,0.27), vec3(0.27,0.31,0.36), lit);
      float raw=vInfo.w; float foring=step(999.5, raw); int pix=int(mod(raw,1000.)+0.5)-1;   // +1000 = elementets egen farge (foring, opt-in R4)
      vec3 pf=pix>=0 ? texture2D(uPalTex, vec2((float(pix)+0.5)/uPalN, 0.5)).rgb : vec3(0.);
      if(pix>=0 && (typ<0.5||typ>2.5)) hvit=mix(pf*0.62*KALD, pf*sf, lit);     // karmfarge lest fra gata
      if(foring>0.5 && (typ<0.5||typ>2.5)) hvit=mix(pf*0.42, pf*0.80*sf, lit);  // foring (elementets egen farge): mørkere, mettet smyg som ikke drukner i glasset
      vec3 c; float gm=0., flate=0.;   // glassflaten i vinduets egen geometri (karm, foring og sprosser utenfor): der nattlyset tennes (PAG-1651)
      if(typ<0.5 || typ>2.5){
        float ramme=foring>0.5?0.16:(spross>9.5?0.12:0.08);   // foring: bredere smyg så den leser på avstand
        // sprosser etter zoom : post og losholt (3,5 cm) og sprossene i nedre ramme (2 cm) holdes minst ~1 px brede
        // på nært hold og tones ut når én piksel blir for stor til å bære dem (fw = meter per piksel), så de ikke griser på avstand
        bool kryss=typ<0.5 && spross>5.5 && spross<6.5, tre=typ<0.5 && spross>6.5 && spross<7.5;   // husark (PAG-1724): krysspost (2 høye ruter nede, 2 lave oppe) og tredelt
        float lo=vSz.y*(typ>2.5?0.5:(kryss?0.66:(tre?0.70:0.62)));
        float pv=abs(m.x-vSz.x*0.5), ph=abs(m.y-lo);
        if(spross>2.5 && spross<5.5) ph=1e3;                                             // tospeils (spross 3): full loddrett midtpost, ingen tverrpost (losholt) -> to høye ruter
        else if(spross>1.5 && m.y<lo) pv=1e3;                             // T-post (spross 2): loddrett post bare i øvre del -> én stor nedre rute, to små øvre
        float qs=(typ<0.5 && vSz.y>1.0 && spross<1.5)?abs(m.y-lo*0.5):1e3; // sprossen midt i nedre ramme: seks ruter (ikke på T-post)
        if(tre){ float t3=vSz.x/3., t6=vSz.x/6.; pv=min(abs(m.x-t3),abs(m.x-2.*t3));                   // tredelt: to poster, losholt; småruter over losholtet
          if(m.y>lo){ pv=min(pv,abs(m.x-t6*floor(m.x/t6+0.5))); ph=min(ph,abs(m.y-(lo+vSz.y)*0.5)); } }
        if(spross>9.5){ float nk=floor(spross/10.+0.01), nr=max(1.,mod(spross,10.)); vec2 cel=vSz/vec2(nk,nr); vec2 g=abs(fract(m/cel+0.5)-0.5)*cel; pv=g.x; ph=g.y; qs=1e3; if(fw>0.09){ pv=abs(m.x-vSz.x*0.5); ph=1e3; } }   // rutenett (ant >= 10: 10*kolonner+rader, f.eks. 44 = 4x4 småruter i to fløyer; på avstand (over 9 cm/px) bare de to fløyene, så karmen leser hvit og glasset mørkt; Isegranhuset 17.11)
        // nærmeste zoom i kartet gir ~0,12–0,17 m per piksel på skjerm med pikseltetthet 1 (0,06–0,08 på mobil): korset (post og
        // losholt) står til 0,2 m/px og er borte ved 0,32; sprossen i nedre ramme bare der det er minst ~8 px per meter
        if(typ<0.5 && bue>4.5 && bue<5.5){   // rundbuevindu (PAG-1756, Tøihuset): rutenett under buen (ant = 10*kolonner+rader), sprosser som stråler ut fra midten i buen
          float r=vSz.x*0.5, cy=vSz.y-r, nk=max(1.,floor(spross/10.+0.01)), nr=max(1.,mod(spross,10.));
          if(m.y<cy){ vec2 cel=vec2(vSz.x/nk, cy/nr); vec2 g=abs(fract(m/cel+0.5)-0.5)*cel; pv=g.x; ph=min(g.y, abs(m.y-cy)); }
          else { vec2 q=m-vec2(r,cy); float a=atan(q.y,q.x), st=3.14159265/(nk+2.); float an=st*floor(a/st+0.5);
            pv=length(q)*abs(sin(a-an)); if(an<0.01 || an>3.13) pv=1e3; ph=min(abs(length(q)-r*0.45), abs(m.y-cy)); }
          qs=1e3; if(fw>0.09){ pv=abs(m.x-r); ph=abs(m.y-cy); }
        }
        float bH=max(0.035,0.5*fw), bS=max(0.02,0.45*fw);                    // halv bredde: minst ~1 px
        float aH=1.-smoothstep(0.20,0.32,fw), aS=1.-smoothstep(0.075,0.13,fw);
        float spr=max(1.-smoothstep(bH-0.5*fw,bH+0.5*fw,pv),1.-smoothstep(bH-0.5*fw,bH+0.5*fw,ph))*aH;   // kanten midt på streken
        spr=max(spr,(1.-smoothstep(bS-0.5*fw,bS+0.5*fw,qs))*aS);
        float inn=smoothstep(ramme-0.5*fw,ramme+0.5*fw,kant);
        glas*=mix(1.,0.8,aS);                                                 // mørkere glass på nært hold: sprossene står ut
        c=mix(hvit, glas, inn); c=mix(c, hvit, spr*inn); gm=inn*(1.-spr);
        if(bue>3.5 && bue<4.5){   // hvite rammer i karm og foring i karmfargen (bue 4, husark PAG-1749: Voldportgt. 69 A): karmen ytterst, rammene og sprossene hvite
          vec3 hr=mix(vec3(0.70,0.70,0.70)*KALD, vec3(0.96,0.94,0.90)*sf, lit); float i2=smoothstep(0.15-0.5*fw,0.15+0.5*fw,kant);
          c=mix(hvit, hr, smoothstep(0.075-0.5*fw,0.075+0.5*fw,kant)); c=mix(c, glas, i2); c=mix(c, hr, spr*i2); gm=i2*(1.-spr); }
        c=mix(c, glas*1.4, smoothstep(0.25,-0.3,(m.x/vSz.x-0.5)+(m.y/vSz.y-0.5))*0.3*inn*(1.-spr));
      } else {
        vec3 dorf=mix(vec3(0.24,0.18,0.15), vec3(0.36,0.26,0.20)*sf, lit);
        if(typ>1.5) dorf=mix(vec3(0.14,0.13,0.13), vec3(0.22,0.20,0.19), lit);
        if(pix>=0) dorf=mix(pf*0.62, pf*sf, lit);                                   // dørfarge lest fra gata
        if(spross>4.5 && spross<5.5) dorf=mix(vec3(0.72,0.72,0.70)*KALD, vec3(0.95,0.94,0.90)*sf, lit);   // hvit dør (ant 5), Isegranhuset 17.11
        if(foring>0.5 && bue<1.5) hvit=mix(pf*0.52, pf*0.82*sf, lit);                // brun dørkarm (opt-in som foringen, R3F): karm i elementets egen farge, litt lysere enn bladet
        c=mix(hvit, dorf, smoothstep(0.07,0.07+fw,kant));
        c=mix(c, dorf*0.75, (1.-smoothstep(0.02,0.02+fw,abs(m.x-vSz.x*0.5)))*step(0.07,kant)*0.6);
        if(spross>20.5 && spross<21.5){   // portal (19.12.2026, Rosinggården): tofløyet fyllingsdør mellom to kannelerte søyler på sokler, bjelkelag og vifteformet overlys. Grunnmål 2,8 × 3,8 m, skaleres med høyden. Utenfor omrisset tegnes ingenting (veggen synes), og under døra er det åpent for trappa
          float s=vSz.y/3.8, fq=fw/s, nf=1.-smoothstep(0.05,0.14,fw); vec2 q=vec2(m.x-vSz.x*0.5, m.y)/s; float ax=abs(q.x), rb=length(vec2(q.x,q.y-3.15));
          if(q.y<0.35 ? (ax<0.74 || ax>1.34) : (q.y<3.15 ? ax>1.40 : rb>0.84)) discard;
          vec3 lyst=mix(vec3(0.70,0.70,0.70)*KALD, vec3(0.96,0.94,0.90)*sf, lit), strek=mix(lyst, lyst*0.58, nf);
          c=lyst*0.88;   // nisjen ligger litt inn
          if(q.y<0.35){ c=mix(lyst, strek, 1.-smoothstep(0.,fq*1.3,min(min(ax-0.74,1.34-ax),0.35-q.y))); }   // soklene under søylene
          else if(q.y<2.69){
            float cx=ax-1.0, bred=(q.y>2.55||q.y<0.45) ? 0.27 : 0.22-0.02*(q.y-0.45)/2.1;   // kapitél og base bredere, skaftet smalner svakt
            if(ax>1.30) c=lyst*0.78;   // skyggen i nisjekanten
            if(abs(cx)<bred){ float rd=sqrt(max(0.,1.-(cx/bred)*(cx/bred))); c=lyst*(0.80+0.20*rd);   // rund søyle: lysest midt på
              float kn=abs(fract(cx/0.075)-0.5)*0.075; if(q.y<2.55 && q.y>0.45) c=mix(c, c*0.84, (1.-smoothstep(0.007,0.007+fq,kn))*nf);   // kannelyrene
              c=mix(c, strek, 1.-smoothstep(0.,fq*1.3,min(bred-abs(cx), min(abs(q.y-2.55),abs(q.y-0.45))))); }
            else if(ax<0.67 && q.y<2.52){ c=lyst;   // karmen
              if(ax<0.55 && q.y<2.45){ c=dorf; float py=mod(q.y-0.35,0.525), fk=min(min(ax-0.07,0.48-ax),min(py-0.07,0.455-py));   // to fløyer, fire fyllinger i hver
                c=mix(c, dorf*0.80, (1.-smoothstep(0.,fq*1.3,abs(fk)))*nf); c=mix(c, dorf*0.55, 1.-smoothstep(0.012,0.012+fq,ax)); }
              else c=mix(c, strek, 1.-smoothstep(0.,fq*1.3,min(abs(ax-0.55),abs(q.y-2.45)))); }
          } else if(q.y<3.15){ c=mix(lyst, strek, 1.-smoothstep(0.,fq*1.3,min(min(abs(q.y-2.69),abs(q.y-2.83)),min(abs(q.y-3.03),min(3.15-q.y,1.40-ax))))); }   // bjelkelaget
          else { c=lyst;   // buen med vifta
            if(rb<0.69){ float dv=3.14159265/9., fr=fract(atan(q.y-3.15,q.x)/dv), st=min(fr,1.-fr)*dv*rb;
              float sp=max(1.-smoothstep(0.011,0.011+fq,st), 1.-smoothstep(0.011,0.011+fq,abs(rb-0.15))); if(rb<0.15) sp=1.;
              sp*=nf; c=mix(glas, lyst, sp); gm=1.-sp; }
            c=mix(c, strek, 1.-smoothstep(0.,fq*1.3,min(abs(rb-0.69),min(0.84-rb,q.y-3.15)))); }
          flate=1.;
        } else if(spross>18.5 && spross<19.5){   // fyllingsport (PAG-1898, Raadhusgt. 17): ramme, rigler og midtfals i elementets farge; fire fyllinger per fløy i felt_farge (palettplass bue-10) med lys list rundt
          int p2=int(bue+0.5)-11; vec3 ff=p2>=0 ? texture2D(uPalTex, vec2((float(p2)+0.5)/uPalN, 0.5)).rgb : vec3(0.42,0.22,0.20);
          vec3 fyl=mix(ff*0.62, ff*sf, lit), list=mix(vec3(0.62,0.62,0.62)*KALD, vec3(0.86,0.86,0.84)*sf, lit);
          float hw=vSz.x*0.5, lx=mod(m.x,hw), st=min(0.13,hw*0.12), rb=0.12, ph=(vSz.y-rb)/4.;
          float ly=m.y-rb*0.5, py=mod(ly,ph);
          float ix=min(lx-st, hw-st-lx), iy=min(py-rb*0.5, ph-rb*0.5-py);
          float inn=step(0.,ix)*step(0.,iy)*step(rb*0.5,m.y)*step(m.y,vSz.y-rb*0.5);
          float fk=min(ix,iy);
          c=dorf;
          c=mix(c, list, inn*(1.-smoothstep(0.03,0.03+fw,fk)));
          c=mix(c, fyl, inn*smoothstep(0.03,0.03+fw,fk));
          c=mix(c, dorf*0.6, (1.-smoothstep(0.015,0.015+fw,abs(m.x-hw))));   // midtfalsen
          flate=1.;
        } else if(bue>1.5 && bue<9.5){   // grønn fløydør med overlys (bue=2, Kaserna etter ombyggingen); bue ≥ 10 er en palettplass (fyllingsport, tettet med felt_farge)
          dorf=mix(vec3(0.10,0.17,0.13), vec3(0.19,0.30,0.23)*sf, lit);
          c=mix(hvit, dorf, smoothstep(0.07,0.07+fw,kant));
          c=mix(c, dorf*0.7, (1.-smoothstep(0.02,0.02+fw,abs(m.x-vSz.x*0.5)))*step(0.07,kant)*0.7);
          float ol=vSz.y-0.78; if(m.y>ol){ float og=smoothstep(0.05,0.05+fw,min(kant,abs(m.y-ol))); c=mix(glas, hvit, 1.-og); gm=og; }   // overlyset er glass; dørbladet lyser ikke
        } else if(spross>7.5 && spross<8.5){   // buet åpning i teglomramming (husark PAG-1724): blad i elementets farge (jern), jernbånd, omramming i tegl
          vec3 tegl=mix(vec3(0.40,0.20,0.16)*KALD, vec3(0.64,0.33,0.25)*sf, lit); float om=min(0.24,vSz.x*0.2);
          c=mix(tegl, dorf, smoothstep(om,om+fw,kant));
          float jb=abs(fract(m.y/0.42)-0.5)*0.42; c=mix(c, dorf*0.5+0.04, (1.-smoothstep(0.02,0.02+fw,jb))*step(om,kant)*(1.-smoothstep(0.05,0.1,fw)));
        } else if(spross>8.5 && spross<9.5 && typ<1.5){   // tofløyet fyllingsdør med overlys i kryssprosser (husark PAG-1724)
          vec3 lyst=mix(vec3(0.70,0.70,0.70)*KALD, vec3(0.96,0.94,0.90)*sf, lit); float ol=vSz.y-min(0.62,vSz.y*0.22);
          c=mix(lyst, dorf, smoothstep(0.08,0.08+fw,kant));
          c=mix(c, dorf*0.65, (1.-smoothstep(0.022,0.022+fw,abs(m.x-vSz.x*0.5)))*step(0.08,kant));                 // midtfalsen
          c=mix(c, dorf*0.8, (1.-smoothstep(0.02,0.02+fw,abs(m.y-ol*0.48)))*step(0.08,kant)*(1.-smoothstep(0.05,0.1,fw)));   // fyllingene
          if(m.y>ol-0.04){ float og=smoothstep(0.05,0.05+fw,min(kant,abs(m.y-ol)));
            float hw=vSz.x*0.5, lx=mod(m.x,hw)/hw, ly=(m.y-ol)/(vSz.y-ol), dg=min(abs(lx-ly),abs(1.-lx-ly))*min(hw,vSz.y-ol);
            float sp=(1.-smoothstep(0.018,0.018+fw,min(dg,abs(m.x-hw))))*(1.-smoothstep(0.06,0.12,fw));
            c=mix(glas, lyst, max(1.-og,sp)); gm=og*(1.-sp); }
        } else if(spross>10.5 && spross<11.5){   // tettet åpning (husark PAG-1749): hvit flat plate med bordlinjer i ramme i elementets farge
          vec3 pl=mix(vec3(0.70,0.70,0.69)*KALD, vec3(0.93,0.92,0.89)*sf, lit); float om=min(0.13,vSz.x*0.1);
          int pt=int(bue+0.5)-11; if(pt>=0){ vec3 pf2=texture2D(uPalTex, vec2((float(pt)+0.5)/uPalN, 0.5)).rgb; pl=mix(pf2*0.75*KALD, pf2*sf, lit); }   // PAG-1973: platen i felt_farge (beige leddport, pb-3); uten felt_farge hvit som før
          c=mix(dorf, pl, smoothstep(om,om+fw,kant)); flate=1.;
          float bl=abs(fract(m.y/0.11)-0.5)*0.11; c=mix(c, pl*0.88, (1.-smoothstep(0.008,0.008+fw,bl))*step(om,kant)*(1.-smoothstep(0.02,0.05,fw)));
        } else if(spross>11.5 && spross<12.5){   // lykt på arm (husark PAG-1749): svart silhuett, armen fra veggfestet til høyre, skjerm og glass under
          // bue 1: speilet (festet til venstre), for lykta som står ut på tvers av veggen (to plater rygg mot rygg, datalag)
          vec2 q=m/vSz; if(bue>0.5) q.x=1.-q.x;
          float arm=step(abs(q.y-0.88),0.03)*step(0.30,q.x)*step(q.x,0.97), fest=step(0.91,q.x)*step(abs(q.y-0.82),0.12),
            heng=step(abs(q.x-0.34),0.03)*step(0.62,q.y)*step(q.y,0.90), sk=step(abs(q.x-0.34),0.06+0.12*(0.64-q.y)/0.14)*step(0.50,q.y)*step(q.y,0.64),
            gl=step(abs(q.x-0.34),0.12)*step(0.18,q.y)*step(q.y,0.50)+step(abs(q.x-0.34),0.05)*step(0.10,q.y)*step(q.y,0.18);
          float stolpe=step(abs(abs(q.x-0.34)-0.12),0.018)*step(0.18,q.y)*step(q.y,0.50);   // hjørnestolpene i glasshuset
          if(max(max(arm,fest),max(max(heng,sk),gl))<0.5) discard;
          c=dorf; if(gl>0.5 && sk<0.5 && stolpe<0.5 && abs(q.y-0.34)>0.015){ c=mix(vec3(0.35,0.33,0.30),vec3(0.55,0.52,0.46)*sf,lit); gm=1.; } flate=1.;
        } else if(spross>12.5 && spross<13.5){   // nedløp (husark PAG-1749): rør i elementets farge, lysere stripe midt i
          c=mix(dorf, dorf*1.9+0.06, (1.-smoothstep(0.0,vSz.x*0.3,abs(m.x-vSz.x*0.42)))*0.5); flate=1.;
        } else if(spross>13.5 && spross<14.5){   // rundbuet tofløyet plankeport (PAG-1756, Tøihuset): loddrette planker og listen rundt, i elementets farge
          c=mix(dorf*1.12, dorf, smoothstep(0.08,0.08+fw,kant));
          float pk=abs(fract(m.x/0.15)-0.5)*0.15; c=mix(c, dorf*0.82, (1.-smoothstep(0.012,0.012+fw,pk))*step(0.08,kant)*(1.-smoothstep(0.03,0.06,fw)));
          c=mix(c, dorf*0.55, (1.-smoothstep(0.025,0.025+fw,abs(m.x-vSz.x*0.5)))*step(0.08,kant)); flate=1.;
        } else if(spross>14.5 && spross<15.5){
          // rundbuet tofløyet glassdør (ant 15, PAG-1756 mottak 2, Vegars foto 1): hvite fløyer fra sokkelen med to fyllinger nede, glass i
          // 2 x 4 ruter per fløy over, bred midtfals mellom fløyene, losholt under buen og overlys i tre felt. Leses som dør, ikke som vindu.
          vec3 lyst=mix(vec3(0.70,0.70,0.70)*KALD, vec3(0.96,0.94,0.90)*sf, lit);
          float r=vSz.x*0.5, cy=vSz.y-r, pan=min(0.95,cy*0.36), k0=0.09;
          float inn=smoothstep(k0-0.5*fw,k0+0.5*fw,kant), nf=1.-smoothstep(0.12,0.25,fw), bw=max(0.025,0.5*fw), pv, ph;
          if(m.y<cy){ float lx=mod(m.x,r), gx=r/2.; vec2 g=abs(fract(vec2(lx/gx, (m.y-pan)/((cy-pan)/4.))+0.5)-0.5)*vec2(gx,(cy-pan)/4.);
            pv=min(g.x, min(lx, r-lx)); ph=min(g.y, abs(m.y-cy)); }
          else { vec2 q=m-vec2(r,cy); float a=atan(q.y,q.x), st=3.14159265/3.; float an=st*floor(a/st+0.5);
            pv=length(q)*abs(sin(a-an)); if(an<0.01 || an>3.13) pv=1e3; ph=abs(m.y-cy); }
          float spr=max(1.-smoothstep(bw-0.5*fw,bw+0.5*fw,pv),1.-smoothstep(bw-0.5*fw,bw+0.5*fw,ph))*nf;
          spr=max(spr, 1.-smoothstep(0.06,0.06+fw,abs(m.y-cy)));                       // losholtet under buen, bredt
          c=mix(lyst, glas, inn); c=mix(c, lyst, spr*inn); gm=inn*(1.-spr);
          if(m.y<pan+0.06){   // fyllingene nede: hvitt treverk, to speil per fløy med skyggekant
            float lx=mod(m.x,r), fx=min(lx-0.12, r-0.12-lx), fy=min(m.y-0.14, pan-0.08-m.y), py=abs(m.y-pan*0.5);
            float sp=step(0.,fx)*step(0.,fy)*step(0.04,py);
            c=lyst; c=mix(c, lyst*0.84, (1.-smoothstep(0.012,0.012+fw,min(abs(fx),abs(fy))))*step(-0.02,fx)*step(-0.02,fy)*step(0.04,py)*nf);
            c=mix(c, lyst*0.93, sp*0.6); gm=0.; }
          float fals=1.-smoothstep(0.035,0.035+fw,abs(m.x-r));                           // midtfalsen mellom fløyene, hele høyden opp til buen
          c=mix(c, lyst*0.62, fals*step(m.y,cy)*step(k0,kant)); gm*=1.-fals*step(m.y,cy);
          c=mix(c, lyst*0.7, (1.-smoothstep(0.03,0.03+fw,m.y))*0.8);                      // terskelen ved sokkelen
        } else if(spross>17.5 && spross<18.5){
          // rundbuet glassdør (ant 15) og glasset lasteluke med hvit panelfylling nede (ant 18), PAG-1756: hvit karm, rutenett nede, stråler i buen
          vec3 lyst=mix(vec3(0.70,0.70,0.70)*KALD, vec3(0.96,0.94,0.90)*sf, lit);
          float r=vSz.x*0.5, cy=vSz.y-r, pan=spross>17.5 ? vSz.y*0.30 : 0.;
          float inn=smoothstep(0.09-0.5*fw,0.09+0.5*fw,kant), pv, ph;
          if(m.y<cy){ vec2 cel=vec2(vSz.x/4., (cy-pan)/4.); vec2 g=abs(fract((m-vec2(0.,pan))/cel+0.5)-0.5)*cel; pv=g.x; ph=min(g.y,abs(m.y-cy)); }
          else { vec2 q=m-vec2(r,cy); float a=atan(q.y,q.x), st=3.14159265/6.; float an=st*floor(a/st+0.5);
            pv=length(q)*abs(sin(a-an)); if(an<0.01 || an>3.13) pv=1e3; ph=min(abs(length(q)-r*0.4), abs(m.y-cy)); }
          float bw=max(0.025,0.5*fw), spr=max(1.-smoothstep(bw-0.5*fw,bw+0.5*fw,pv),1.-smoothstep(bw-0.5*fw,bw+0.5*fw,ph))*(1.-smoothstep(0.12,0.25,fw));
          spr=max(spr, (1.-smoothstep(0.03,0.03+fw,abs(m.x-r)))*step(m.y,cy)*step(pan,m.y));   // midtposten mellom fløyene
          c=mix(lyst, glas, inn); c=mix(c, lyst, spr*inn); gm=inn*(1.-spr);
          if(m.y<pan){ float bl=abs(fract(m.y/0.12)-0.5)*0.12; c=mix(lyst, lyst*0.86, (1.-smoothstep(0.008,0.008+fw,bl))*(1.-smoothstep(0.02,0.05,fw))); gm=0.; }
        } else if(spross>15.5 && spross<16.5){   // tettet rundbuevindu (PAG-1756): murt igjen i elementets farge (teglen), buen står som en ring av stående stein
          vec3 tg=mix(pf*0.66*KALD, pf*sf, lit)*0.94; float om=min(0.16,vSz.x*0.12);
          float r=vSz.x*0.5, cy=vSz.y-r; bool iBue=m.y>cy;
          float by=m.y/0.082, fy=fract(by), bx=m.x/0.27+0.5*mod(floor(by),2.), fx=fract(bx);
          float fu=max(1.-smoothstep(0.,0.12,min(fy,1.-fy)), 1.-smoothstep(0.,0.05,min(fx,1.-fx)))*(1.-smoothstep(0.015,0.03,fw));
          c=mix(tg, tg*1.2+0.04, fu*0.6);
          if(iBue){ vec2 q=m-vec2(r,cy); float a=atan(q.y,q.x); float sk=abs(fract(a/0.11)-0.5);
            float ring=1.-smoothstep(om-0.5*fw,om+0.5*fw,kant); c=mix(c, mix(tg*0.86, tg*1.25+0.05, smoothstep(0.38,0.5,sk)*(1.-smoothstep(0.02,0.04,fw))), ring); }
          else { float sid=1.-smoothstep(0.03,0.03+fw,kant); c=mix(c, tg*0.8, sid*0.5); }
          flate=1.;
        } else if(spross>16.5 && spross<17.5){   // treskodde som står åpen (PAG-1756): loddrette planker og to tverrlister i elementets farge
          c=mix(dorf*1.1, dorf, smoothstep(0.04,0.04+fw,kant));
          float pk=abs(fract(m.x/0.13)-0.5)*0.13; c=mix(c, dorf*0.75, (1.-smoothstep(0.01,0.01+fw,pk))*(1.-smoothstep(0.03,0.06,fw)));
          float tl=min(abs(m.y-vSz.y*0.2),abs(m.y-vSz.y*0.8)); c=mix(c, dorf*1.18, 1.-smoothstep(0.06,0.06+fw,tl)); flate=1.;
        } else if(spross>8.5 && spross<9.5){   // tofløyet plankeport med rett overkant og gangdør i høyre fløy (husark PAG-1724)
          c=mix(dorf*1.18, dorf, smoothstep(0.09,0.09+fw,kant));                                                       // listen rundt
          float pk=abs(fract(m.x/0.16)-0.5)*0.16; c=mix(c, dorf*0.8, (1.-smoothstep(0.012,0.012+fw,pk))*step(0.09,kant)*(1.-smoothstep(0.03,0.06,fw)));
          c=mix(c, dorf*0.55, (1.-smoothstep(0.025,0.025+fw,abs(m.x-vSz.x*0.5)))*step(0.09,kant));
          float gx0=vSz.x*0.6, gx1=vSz.x*0.9, gy=min(2.0,vSz.y*0.72);
          float gd=min(min(abs(m.x-gx0),abs(m.x-gx1)),abs(m.y-gy)), inG=step(gx0-0.03,m.x)*step(m.x,gx1+0.03)*step(m.y,gy+0.03);
          c=mix(c, dorf*0.5, (1.-smoothstep(0.022,0.022+fw,gd))*inG);
        }
      }
      c=mix(c, mix(glas,hvit,0.35), smoothstep(0.22,0.4,fw)*0.6*(1.-flate));   // flate (tettet åpning, lykt, nedløp): ikke glass på avstand   // langt unna: vinduet blir en flate (etter sprossene)
      { float paa=vPaa;   // to av tre vinduer har lys inne om kvelden (per vindu, satt i vertex – PAG-1496)
        // lyset følger glassflaten slik dagvinduet tegner den (gm), ikke fargen: mørk karm, foring og sprosser blir stående, og dører (typ 1) og
        // porter (typ 2) lyser ikke – før PAG-1651 tente en lyshetsterskel hele dørbladet og alt mørkt treverk rundt glasset
        c=kveld(c); c=mix(c, vec3(1.0,0.80,0.46)*1.15, natt*paa*gm); }
      gl_FragColor=vec4(c,1.);
      #include <colorspace_fragment>
    }`
});
const _X=new THREE.Vector3(), _Y=new THREE.Vector3(0,1,0), _Z=new THREE.Vector3(), _M=new THREE.Matrix4();
// vinduer for ett bygg: instansmatriser + info. aBygg = byggindeks + 1 (0 = ikke et bygg), så løft og vekst leses fra hus-teksturen
// gatene (landskap.veier) som punkter hver 2. meter i et rutenett på 10 m, til å finne veggen som vender mot gata
const VEI_RUTE=new Map();
((DATA.landskap&&DATA.landskap.veier)||[]).forEach(v=>{ const P=v.p; for(let k=1;k<P.length;k++){ const a=P[k-1], c=P[k], n=Math.max(1,Math.ceil(Math.hypot(c[0]-a[0],c[1]-a[1])/2));
  for(let j=0;j<=n;j++){ const x=a[0]+(c[0]-a[0])*j/n, y=a[1]+(c[1]-a[1])*j/n, key=Math.floor(x/10)+','+Math.floor(y/10); if(!VEI_RUTE.has(key)) VEI_RUTE.set(key,[]); VEI_RUTE.get(key).push([x,y]); } } });
function veiAvstand(x,y){ let m=Infinity; const i0=Math.floor(x/10), j0=Math.floor(y/10);
  for(let i=i0-2;i<=i0+2;i++) for(let j=j0-2;j<=j0+2;j++){ const L=VEI_RUTE.get(i+','+j); if(L) for(const q of L) m=Math.min(m, Math.hypot(q[0]-x,q[1]-y)); } return m; }
// husfoten ved gata: høyeste bakke langs veggene mot gata (vei innenfor 8 m), så ingen gatevegg synker; der gata faller langs huset,
// fyller grunnmuren ned til bakken. Uten gatevegg innenfor 8 m: laveste bakke langs veggen nærmest en vei (innenfor 20 m); ellers medianen.
function gateFot(pts){ if(!BK || !pts || pts.length<3) return bakkeFot(pts);
  let best=null, gate=-Infinity;
  for(let k=0;k<pts.length;k++){ const a=pts[k], c=pts[(k+1)%pts.length], L=Math.hypot(c[0]-a[0],c[1]-a[1]); if(L<2.5) continue;
    const d=veiAvstand((a[0]+c[0])/2,(a[1]+c[1])/2);
    if(d<=8){ const n=Math.max(1,Math.ceil(L/0.5)); for(let j=1;j<n;j++) gate=Math.max(gate, bakke(a[0]+(c[0]-a[0])*j/n, a[1]+(c[1]-a[1])*j/n)); }
    if(d<20 && (!best || d<best.d)) best={d,a,c,L}; }
  if(gate>-Infinity) return gate;
  if(best){ let m=Infinity; const n=Math.max(1,Math.ceil(best.L/0.5)); for(let j=0;j<=n;j++) m=Math.min(m, bakke(best.a[0]+(best.c[0]-best.a[0])*j/n, best.a[1]+(best.c[1]-best.a[1])*j/n)); return m; }
  const v=[]; for(let k=0;k<pts.length;k++){ const a=pts[k], c=pts[(k+1)%pts.length], n=Math.max(1,Math.ceil(Math.hypot(c[0]-a[0],c[1]-a[1]))); for(let j=0;j<n;j++) v.push(bakke(a[0]+(c[0]-a[0])*j/n, a[1]+(c[1]-a[1])*j/n)); }
  v.sort((p,q)=>p-q); return v[v.length>>1]; }
// testinngang (regel 48): hus som står under bakken langs en vegg mot gata (vei innenfor 8 m), mer enn grensa (m)
window.__fotSjekk=(grense=0.3)=>{ const ut=[]; (DATA.bygg||[]).forEach((b,i)=>{ const P=b.p; if(!BK || b.skjul || !P || P.length<3) return; const f=b.fot!=null ? b.fot : gateFot(P);
  for(let k=0;k<P.length;k++){ const a=P[k], c=P[(k+1)%P.length], L=Math.hypot(c[0]-a[0],c[1]-a[1]); if(L<2.5 || veiAvstand((a[0]+c[0])/2,(a[1]+c[1])/2)>8) continue;
    let m=-Infinity; const n=Math.max(1,Math.ceil(L/0.5)); for(let j=1;j<n;j++) m=Math.max(m, bakke(a[0]+(c[0]-a[0])*j/n, a[1]+(c[1]-a[1])*j/n));
    if(m-f>grense){ ut.push({id:b.id, i, under:+(m-f).toFixed(2), vegg:k}); break; } } }); return ut; };
// testinngang: husfoten kartet tegner huset på (b.fot eller gatefoten), og laveste bakke langs omrisset (PAG-1758)
// testinngang (PAG-1778): bakken langs hver vegg (hver meter) og ved trappene, for å kontrollere fot per fasade
window.__veggBakke=id=>{ const b=(DATA.bygg||[]).find(x=>x.id===id); if(!b||!b.p) return null; const P=b.p, fot=b.fot!=null?b.fot:gateFot(P), V=[];
  for(let k=0;k<P.length;k++){ const a=P[k], c=P[(k+1)%P.length], L=Math.hypot(c[0]-a[0],c[1]-a[1]), n=Math.max(1,Math.round(L)), r=[]; for(let j=0;j<=n;j++) r.push(+(bakke(a[0]+(c[0]-a[0])*j/n, a[1]+(c[1]-a[1])*j/n)-fot).toFixed(2)); V.push({k,a,c,L:+L.toFixed(2),vei:+veiAvstand((a[0]+c[0])/2,(a[1]+c[1])/2).toFixed(1),r}); }
  return {fot:+fot.toFixed(2), V, trapper:(b.trapper||[]).map(T=>({x:T.x,y:T.y,h:T.h,trinn:T.trinn,dyp:T.dyp,ved:+(bakke(T.x+T.n[0]*0.3,T.y+T.n[1]*0.3)-fot).toFixed(2),ut:+(bakke(T.x+T.n[0]*T.dyp,T.y+T.n[1]*T.dyp)-fot).toFixed(2)}))}; };
window.__husarkHus=()=>(DATA.bygg||[]).filter(b=>b.fasade_kilde==='husark').map(b=>b.id);
window.__husFot=id=>{ const b=(DATA.bygg||[]).find(x=>x.id===id); if(!b||!b.p) return null; return {fot:b.fot!=null?b.fot:gateFot(b.p), bakkeFot:bakkeFot(b.p), h:b.h}; };
function vindusData(V, i, b, fot=0){
  const mats=[], info=new Float32Array(V.length*4), nrm=new Float32Array(V.length*3), bygg=new Float32Array(V.length).fill(i+1);
  V.forEach((v,k)=>{
    const [x,y,z,tx,ty,nx,ny,w,h,typ,bue,ant]=v;
    _X.set(-tx,0,ty); _Z.set(nx,0,-ny);   // høyrehendt basis (ellers snus trekantene og plata vises ikke)
    _M.makeBasis(_X.clone().multiplyScalar(w), _Y.clone().multiplyScalar(h), _Z);
    _M.setPosition(x+nx*0.05, z+fot, -(y+ny*0.05));
    mats.push(_M.clone());
    const egetPix=palIx(v[12]);   // elementets egen farge satt (foring) -> opt-in bredere/mørkere smyg (+1000-flagg)
    const bareKarm=v[13]==='karm';   // listverk per fasade (PAG-1978): fasadens karmfarge, uten foringen
    const pix=egetPix || palIx(b && (typ>0.5 && typ<2.5 ? b.dor_farge : b.karm_farge));
    const bueI=((ant===19 || ant===11) && v[13]) ? 10+palIx(v[13]) : bue;   // PAG-1973: også tettet med felt_farge (platen)
      // fyllingsport (PAG-1898): fyllingenes palettplass i bue (10 + plass)
    info.set([typ,bueI,ant, (egetPix && !bareKarm) ? pix+1000 : pix],k*4); nrm.set([nx,0,-ny],k*3);
  });
  return {mats, info, nrm, bygg};
}
function lagVinduer(deler){
  const n=deler.reduce((a,d)=>a+d.mats.length,0);
  const im=new THREE.InstancedMesh(VIND_GEO.clone(), vindMat, n);
  const info=new Float32Array(n*4), nrm=new Float32Array(n*3), bygg=new Float32Array(n); let k=0;
  deler.forEach(d=>{ d.mats.forEach((m,j)=>{ im.setMatrixAt(k,m); info.set(d.info.subarray(j*4,j*4+4),k*4); nrm.set(d.nrm.subarray(j*3,j*3+3),k*3); bygg[k]=d.bygg[j]; k++; }); });
  im.geometry.setAttribute('aInfo',new THREE.InstancedBufferAttribute(info,4));
  im.geometry.setAttribute('aNorm',new THREE.InstancedBufferAttribute(nrm,3));
  im.geometry.setAttribute('aBygg',new THREE.InstancedBufferAttribute(bygg,1));
  im.frustumCulled=false; im.customDepthMaterial=husDybde;
  return im;
}
const PIPE_GEO=new THREE.BoxGeometry(0.9,3.4,0.75), KAPP_GEO=new THREE.BoxGeometry(1.08,0.2,0.92);
// utvider en takflate e meter i sitt eget plan (nabotak i en rekke overlapper, ingen lyse sprekker langs møner)
function utvidFlate(f,e){ const n=f.length; if(n<3) return f;
      let cx=0,cy=0; f.forEach(q=>{cx+=q[0]/n; cy+=q[1]/n;});
      // planet t = a*x + b*y + c fra de tre punktene som spenner størst trekant
      let best=null, A=0; for(let i=0;i<n;i++) for(let j=i+1;j<n;j++) for(let k=j+1;k<n;k++){ const p=f[i],q=f[j],r=f[k]; const ar=Math.abs((q[0]-p[0])*(r[1]-p[1])-(r[0]-p[0])*(q[1]-p[1])); if(ar>A){A=ar;best=[p,q,r];} if(n>12&&k>i+6) break; }
      if(!best||A<1e-6) return f; const [p,q,r]=best;
      const ux=q[0]-p[0],uy=q[1]-p[1],ut=q[2]-p[2], vx=r[0]-p[0],vy=r[1]-p[1],vt=r[2]-p[2];
      const nx=uy*vt-ut*vy, ny=ut*vx-ux*vt, nz=ux*vy-uy*vx; if(Math.abs(nz)<1e-9) return f;
      const pa=-nx/nz, pb=-ny/nz, pc=p[2]-pa*p[0]-pb*p[1];
      return f.map(v=>{ let dx=v[0]-cx, dy=v[1]-cy; const L=Math.hypot(dx,dy)||1; const x=v[0]+dx/L*e, y=v[1]+dy/L*e; return [x,y,Math.max(0,pa*x+pb*y+pc)]; }); }
// ---- samleren: alle vanlige hus slås sammen til ett nett per materiale (tegnekall: ett per materiale, ikke sju per hus).
// Spesielle bygg (kirka, bygg med deler, portbygg som 10_porter bygger om) beholdes som egne grupper.
const PORT_BYGG=new Set((DATA.porter||[]).map(p=>p.bygg));
const samler=new Map();            // materiale -> [geometrier]
const husDeler=new Map();          // byggindeks -> [{mesh, start, antall}] fylles når nettene er bygd (til peking)
const vinduSamling=[];             // vindusdata for alle vanlige hus -> ett instansert nett
const _mSamle=new THREE.Matrix4();
// husark-hus (PAG-1737): fargen er et attributt, ikke et materiale. Bitene flyttes til det felles attributtmaterialet (matA) og får
// sin egen farge og skyggetone per punkt, så hver nye farge i et husark er gratis i tegnekall. Andre hus tegnes som før.
const FARGE_ATTR=Q0.get('fargeattr')!=='0';
function samleMesh(mesh, matrise, i, topp){
  const attr=FARGE_ATTR && DATA.bygg[i] && DATA.bygg[i].fasade_kilde==='husark';
  biterAv(mesh, matrise, []).forEach(([m0,bit])=>{
    const k=bit.getAttribute('position').count;
    let m=m0;
    if(attr && m0.userData && m0.userData.farge && !m0.userData.vindu){ m=matA(m0); const c=m0.userData.farge, s=m0.userData.skygge;
      const o=m0.userData.opt||{}, fr=o.tegl?2:0, fg=o.forv?2:0, fb=TEKSTUR?((o.panel?2:0)+(o.puss?4:0)):0;   // murstein og forvitret tak som flagg i skyggetonen (+2), ikke egne materialer (PAG-1756)
      const F=new Float32Array(k*3), S=new Float32Array(k*3); for(let j=0;j<k;j++){ F[j*3]=c.r; F[j*3+1]=c.g; F[j*3+2]=c.b; S[j*3]=s.r+fr; S[j*3+1]=s.g+fg; S[j*3+2]=s.b+fb; }
      bit.setAttribute('aFarge', new THREE.BufferAttribute(F,3)); bit.setAttribute('aSkygge', new THREE.BufferAttribute(S,3)); }
    bit.setAttribute('aBygg', new THREE.BufferAttribute(new Float32Array(k).fill(i+1),1));
    bit.setAttribute('aTopp', new THREE.BufferAttribute(new Float32Array(k).fill(m0===mesh.material?.[1] ? topp : 0),1));   // tegnede vinduer bare på sideveggene
    bit.userData.bygg=i;
    if(!samler.has(m)) samler.set(m,[]); samler.get(m).push(bit);
  });
}
function samleObjekt(obj, forelder, i, topp){   // mesh eller gruppe med barn; strek (LineSegments) hoppes over
  obj.updateMatrix(); _mSamle.multiplyMatrices(forelder, obj.matrix); const m=_mSamle.clone();
  if(obj.isMesh) samleMesh(obj, m, i, topp);
  obj.children.forEach(c=>samleObjekt(c, m, i, topp));
}
// polygon utvidet d meter utover (sokkel oppå veggen uten å flimre)
function utvidPoly(P,d){ let A=0; for(let k=0;k<P.length;k++){ const a=P[k],c=P[(k+1)%P.length]; A+=a[0]*c[1]-c[0]*a[1]; } const sg=A>0?1:-1;
  return P.map((q,k)=>{ const a=P[(k-1+P.length)%P.length], c=P[(k+1)%P.length];
    const n1=[(q[1]-a[1]),-(q[0]-a[0])], n2=[(c[1]-q[1]),-(c[0]-q[0])]; const l1=Math.hypot(...n1)||1, l2=Math.hypot(...n2)||1;
    const m=[(n1[0]/l1+n2[0]/l2)/2*sg,(n1[1]/l1+n2[1]/l2)/2*sg]; const lm=Math.hypot(...m)||1; const f=d/Math.max(lm,0.3);
    return [q[0]+m[0]/lm*f*lm, q[1]+m[1]/lm*f*lm]; }); }
function iPoly(p,f){ let inne=false; for(let k=0,j=f.length-1;k<f.length;j=k++){ const a=f[k],c=f[j]; if((a[1]>p[1])!==(c[1]>p[1]) && p[0]<(c[0]-a[0])*(p[1]-a[1])/(c[1]-a[1]+1e-12)+a[0]) inne=!inne; } return inne; }
function planZ(f,x,y){ const [a,b2,c]=f; const ux=b2[0]-a[0],uy=b2[1]-a[1],uz=b2[2]-a[2],vx=c[0]-a[0],vy=c[1]-a[1],vz=c[2]-a[2];
  const nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx; if(Math.abs(nz)<1e-9) return a[2]; return a[2]-(nx*(x-a[0])+ny*(y-a[1]))/nz; }
// ---- landemerker (natt/landemerker): gjenbrukbare elementer som styres av data, ikke engangsfikser ----
// prisme: polygon (modellmeter) løftet fra z0 til z1; [topp, sider] som husene
function prisme(P, z0, z1, mTopp, mSide){ const g=new THREE.ExtrudeGeometry(polyShape(P),{depth:Math.max(0.01,z1-z0),bevelEnabled:false}); g.rotateX(-Math.PI/2); g.translate(0,z0,0);
  const m=new THREE.Mesh(g,[mTopp,mSide]); m.castShadow=m.receiveShadow=true; return m; }
function ring(c, r, n, rot){ return Array.from({length:n},(_,k)=>{ const a=rot+k*2*Math.PI/n; return [c[0]+r*Math.cos(a), c[1]+r*Math.sin(a)]; }); }
// TÅRN (bygg.deler[] med form 'taarn'): mangekantet skaft, utkraget brystning på konsoller med tinder, flatt tak innenfor, flaggstang,
// ett rundbuevindu per side. Alle mål i data: {c, r (omskrevet radius), sider, rot (grader), skaft (skaftets topp), h (tindenes topp),
// ut (utkraging), tinde_h, tinder (antall), vegg, veggs, topp (takfarge), vinduer {z (midt), b, h}, stang (over taket), flagg [r,g,b]}.
// Første bruk: tårnet på rådhuset (bnr-193972012): form fra Kvartal14.ai, plass og høyde fra Kartverkets DOM.
function bygTaarn(t, grp){
  // landemerke (Vegar): visningsskala forstørrer tårnet fra bakken; de målte tallene i dataene står
  const f=t.visningsskala||1;
  if(f!==1) t=Object.assign({}, t, {skaft:t.skaft*f, h:t.h*f, r:t.r*Math.sqrt(f), tinde_h:(t.tinde_h||0.7)*Math.sqrt(f), stang:t.stang&&t.stang*f,
    vinduer:t.vinduer&&Object.assign({}, t.vinduer, {z:t.vinduer.z*f, b:t.vinduer.b*Math.sqrt(f), h:t.vinduer.h*Math.sqrt(f)})});
  const n=t.sider||8, rot=THREE.MathUtils.degToRad(t.rot||0)+Math.PI/n, r=t.r, ut=t.ut||0.4, th=t.tinde_h||0.7;
  const mv=mat(t.vegg||[236,214,180],false,t.veggs), mt=mat(t.topp||[120,160,138],false);
  const kv=t.skaft, kr=t.krage||0.7;                               // konsollbåndet: to trinn ut til brystningen
  grp.add(prisme(ring(t.c,r,n,rot),0,kv,mt,mv));
  grp.add(prisme(ring(t.c,r+ut*0.45,n,rot),kv,kv+kr*0.45,mv,mv));
  grp.add(prisme(ring(t.c,r+ut,n,rot),kv+kr*0.45,t.h-th,mt,mv));     // brystning; toppen er taket innenfor (flatt, takfargen)
  const R=r+ut, nt=t.tinder||2*n, bt=2*R*Math.sin(Math.PI/n)*n/nt*0.55;
  for(let k=0;k<nt;k++){ const a=rot+Math.PI/n+k*2*Math.PI/nt, cx=t.c[0]+(R-0.18)*Math.cos(a), cy=t.c[1]+(R-0.18)*Math.sin(a);
    const ta=[-Math.sin(a),Math.cos(a)], na=[Math.cos(a),Math.sin(a)], q=(u,v)=>[cx+ta[0]*u+na[0]*v, cy+ta[1]*u+na[1]*v];
    grp.add(prisme([q(-bt/2,-0.18),q(bt/2,-0.18),q(bt/2,0.18),q(-bt/2,0.18)],t.h-th,t.h,mv,mv)); }
  if(t.stang){ const g=new THREE.CylinderGeometry(0.05,0.07,t.stang,6); const s=new THREE.Mesh(g,mat([240,240,236],false)); s.position.set(t.c[0],t.h-th+t.stang/2,-t.c[1]); s.castShadow=true; grp.add(s);
    if(t.flagg){ const f=new THREE.Mesh(new THREE.BoxGeometry(1.6,1.1,0.03),mat(t.flagg,false)); f.position.set(t.c[0]+0.85,t.h-th+t.stang-0.6,-t.c[1]); f.castShadow=true; grp.add(f); } }
  if(t.vinduer){ const ap=r*Math.cos(Math.PI/n), V=[];
    for(let k=0;k<n;k++){ const a=rot+Math.PI/n+k*2*Math.PI/n, nx=Math.cos(a), ny=Math.sin(a);
      V.push([t.c[0]+nx*ap, t.c[1]+ny*ap, t.vinduer.z, ny, -nx, nx, ny, t.vinduer.b, t.vinduer.h, 0, 1, 1]); }
    grp.add(lagVinduer([vindusData(V,-1)])); }
}
// ARKADE (bygg.arkader[]): rekke av rundbuer med dybde langs en vegg, som geometri (leses på kartzoom): en ramme i veggfargen stikker
// dybde ut fra veggen, åpningene er buede hull med mørk bakvegg. {a, b (veggens ender), z0 (åpningenes bunn), h (buens topp), topp
// (rammens overkant), n, bredde (åpningens), dybde, mork [r,g,b] (bakveggen: åpen hall eller glass i skygge)}. Første bruk: arkaden på
// 13394024 (Kvartal10) og de store rundbuene i rådhusfasaden (Kvartal14).
function bygArkade(A, pts, wall, dim, veggs){
  let [a,b]=[A.a,A.b]; let L=Math.hypot(b[0]-a[0],b[1]-a[1]); if(L<0.5) return null;
  let tx=(b[0]-a[0])/L, ty=(b[1]-a[1])/L, nx=-ty, ny=tx;          // høyrehendt: (langs, opp, normal)
  if(iPoly([(a[0]+b[0])/2+nx*0.3,(a[1]+b[1])/2+ny*0.3],pts)){ [a,b]=[b,a]; tx=-tx; ty=-ty; nx=-nx; ny=-ny; }
  const n=A.n, w=A.bredde, d=A.dybde||0.4, top=A.topp, z0=A.z0||0, rr=w/2, yb=Math.max(z0+0.1,A.h-rr);
  const sh=new THREE.Shape(); sh.moveTo(0,0); sh.lineTo(L,0); sh.lineTo(L,top); sh.lineTo(0,top); sh.closePath();
  for(let k=0;k<n;k++){ const u=(k+0.5)*L/n, hp=new THREE.Path(); hp.moveTo(u-rr,z0); hp.lineTo(u+rr,z0); hp.lineTo(u+rr,yb); hp.absarc(u,yb,rr,0,Math.PI,false); hp.lineTo(u-rr,z0); sh.holes.push(hp); }
  const g=new THREE.ExtrudeGeometry(sh,{depth:d,curveSegments:10,bevelEnabled:false});
  const M=new THREE.Matrix4().makeBasis(new THREE.Vector3(tx,0,-ty), new THREE.Vector3(0,1,0), new THREE.Vector3(nx,0,-ny)); M.setPosition(a[0]+nx*0.02, 0, -(a[1]+ny*0.02));
  g.applyMatrix4(M);
  const grp=new THREE.Group(); const ram=new THREE.Mesh(g,mat(wall,dim,veggs,{ds:true})); ram.castShadow=ram.receiveShadow=true; grp.add(ram);
  const bg=new THREE.PlaneGeometry(L,top); bg.translate(L/2,top/2,0.012); bg.applyMatrix4(M);
  // bakveggen i buegangen ligger i dyp skygge: mørk og nøytral både i sol og skygge (ikke brunlig av sollyset)
  const mk=A.mork||[34,33,33], bak=new THREE.Mesh(bg,mat(mk,false,mk.map(c=>Math.round(c*0.8)))); bak.receiveShadow=true; grp.add(bak);
  // felt over arkaden (A.felt {z0, z1, bredde, dybde}, natt/atrium): etasjen over har høye innfelte felt med samme deling som buene,
  // lisener mellom; en plate i veggfargen fra rammens overkant til z1 med hull, og innfeltene en tone mørkere (Kvartal10: 13394024)
  if(A.felt){ const F=A.felt, z1=F.z1, sf=new THREE.Shape(); sf.moveTo(0,top); sf.lineTo(L,top); sf.lineTo(L,z1+0.2); sf.lineTo(0,z1+0.2); sf.closePath();
    for(let k=0;k<n;k++){ const u=(k+0.5)*L/n, hp=new THREE.Path(); hp.moveTo(u-F.bredde/2,F.z0); hp.lineTo(u+F.bredde/2,F.z0); hp.lineTo(u+F.bredde/2,z1); hp.lineTo(u-F.bredde/2,z1); hp.lineTo(u-F.bredde/2,F.z0); sf.holes.push(hp); }
    const gf=new THREE.ExtrudeGeometry(sf,{depth:F.dybde||0.15,bevelEnabled:false}); gf.applyMatrix4(M);
    const fm=new THREE.Mesh(gf,mat(wall,dim,veggs,{ds:true})); fm.castShadow=fm.receiveShadow=true; grp.add(fm);
    const inn=wall.map(c=>Math.round(c*0.84)), bf=new THREE.PlaneGeometry(L,z1-F.z0); bf.translate(L/2,(F.z0+z1)/2,0.012); bf.applyMatrix4(M);
    const bm=new THREE.Mesh(bf,mat(inn,dim,inn.map(c=>Math.round(c*0.8)))); bm.receiveShadow=true; grp.add(bm); }
  return grp;
}
// ATRIUM (bygg.atrium): innglasset gårdsrom i en ring av tak (ringtaket står i tak2/gavl2, regnet av verktoy/landemerker.py).
// Her tegnes karmen og glasset: {gaard (gårdsrommets omriss, glass med karm), kant (karmens bredde), z (karmens fot = takfoten),
// topp (glassets topp), glass, ramme}. Firkantet gårdsrom: glassvalm med mønet langs den lange siden, kvadrat = pyramide.
// Gratene og mønet får sprosser i karmfargen, flatene tre sprosser hver vei. Første bruk: 16308102 (Kvartal14, ortofoto 2024).
function strimmel(p, q, r, m){ const a=new THREE.Vector3(...p), c=new THREE.Vector3(...q), L=a.distanceTo(c); if(L<0.05) return null;
  const g=new THREE.CylinderGeometry(r,r,L,4,1,true); g.translate(0,L/2,0);
  const s=new THREE.Mesh(g,m); s.position.copy(a); s.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), c.clone().sub(a).normalize()); return s; }
function bygAtrium(A){
  const grp=new THREE.Group(), G=A.gaard, n=G.length; if(n<3) return null;
  const k=A.kant||0.4, zk=A.z+0.25, mr=mat(A.ramme||[226,226,220],false), mg=mat(A.glass||[104,122,146],false);
  // karmen: gårdsrommet minus glasset, flat i karmhøyden
  const inn=utvidPoly(G,-k), sh=polyShape(G); sh.holes.push(new THREE.Path(inn.map(q=>new THREE.Vector2(q[0],q[1]))));
  const kg=new THREE.ExtrudeGeometry(sh,{depth:zk-A.z+0.05,bevelEnabled:false}); kg.rotateX(-Math.PI/2); kg.translate(0,A.z-0.05,0);
  const km=new THREE.Mesh(kg,[mr,mr]); km.castShadow=km.receiveShadow=true; grp.add(km);
  // glasset: firkant -> valm (mønet langs den lange siden), ellers pyramide mot tyngdepunktet
  let fl=[], mone=null;
  if(inn.length===4){ let P=inn.map(q=>[q[0],q[1]]); const L=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1]);
    if(L(P[1],P[2])>L(P[0],P[1])) P=[P[1],P[2],P[3],P[0]];
    const l=L(P[0],P[1]), w=L(P[1],P[2])/2, u=[(P[1][0]-P[0][0])/l,(P[1][1]-P[0][1])/l], e=Math.min(w,l/2);
    const m0=[(P[0][0]+P[3][0])/2+u[0]*e,(P[0][1]+P[3][1])/2+u[1]*e], m1=[(P[1][0]+P[2][0])/2-u[0]*e,(P[1][1]+P[2][1])/2-u[1]*e];
    mone=[m0,m1]; fl=[[P[0],P[1],m1,m0],[P[1],P[2],m1],[P[2],P[3],m0,m1],[P[3],P[0],m0]]; }
  else { const c=inn.reduce((s,q)=>[s[0]+q[0]/inn.length,s[1]+q[1]/inn.length],[0,0]); mone=[c,c]; fl=inn.map((q,j)=>[q,inn[(j+1)%inn.length],c]); }
  const Z=q=>(q===mone[0]||q===mone[1])?A.topp:zk, P3=q=>[q[0],Z(q),-q[1]];
  const pos=[]; fl.forEach(f=>{ for(let j=1;j<f.length-1;j++) [f[0],f[j],f[j+1]].forEach(q=>pos.push(...P3(q))); });
  const gg=new THREE.BufferGeometry(); gg.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); gg.computeVertexNormals();
  const gm=new THREE.Mesh(gg,mat(A.glass||[104,122,146],false,null,{ds:true})); gm.castShadow=gm.receiveShadow=true; grp.add(gm);
  // sprosser: grater og møne, og tre sprosser fra karmen mot gratene på hver flate (som i fotoet: lyse linjer i glasset)
  const rib=(p,q,r)=>{ const s=strimmel(p,q,r,mr); if(s){ s.castShadow=true; grp.add(s); } };
  fl.forEach(f=>{ const a=f[0], b=f[1], top=f.length===4?[f[3],f[2]]:[f[2],f[2]];
    rib(P3(b),P3(f[2]),0.07);
    for(let s=1;s<=3;s++){ const t=s/4, q0=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t], q1=[top[0][0]+(top[1][0]-top[0][0])*t,top[0][1]+(top[1][1]-top[0][1])*t];
      const p=P3(q0), q=[q1[0],A.topp,-q1[1]]; p[1]+=0.02; q[1]+=0.02; rib(p,q,0.035); } });
  if(mone[0]!==mone[1]) rib(P3(mone[0]),P3(mone[1]),0.07);
  return grp;
}
// ---- kanon og kanonplattform (PAG-1758, Vegars foto 22.11 ved Provianthuset) ----
// Kanon: svart løp av støpejern, avsmalnende, med kule bak; lavett i rødmalt tre (to vanger som går skrått bakover og ned til bakken,
// tverrstykker); to massive hjul (skiver) med gule kanter og nav; underlag av planker. Lokalt: +x er munningen, origo er akselen på
// plankene. K = {lop, hjul, lop_farge, lavett_farge, kant_farge, planke_farge}
function bygKanon(K){
  const g=new THREE.Group(), R=(K.hjul||1)/2, L=K.lop||2.7;
  const mL=mat(K.lop_farge||[40,40,42],false), mR=mat(K.lavett_farge||[168,70,52],false), mK=mat(K.kant_farge||[214,170,70],false), mP=mat(K.planke_farge||[122,114,102],false);
  const boks=(sx,sy,sz,m,x,y,z)=>{ const o=new THREE.Mesh(new THREE.BoxGeometry(sx,sy,sz),m); o.position.set(x,y,z); o.castShadow=o.receiveShadow=true; g.add(o); return o; };
  for(let k=0;k<5;k++) boks(3.6,0.05,0.26,mP,-0.75,-0.025,-0.76+k*0.38);                     // plankene
  [-1,1].forEach(s=>{
    const w=new THREE.Mesh(new THREE.CylinderGeometry(R,R,0.12,20),mR); w.geometry.rotateX(Math.PI/2); w.position.set(0,R,s*0.6); w.castShadow=true; g.add(w);
    const r=new THREE.Mesh(new THREE.TorusGeometry(R-0.03,0.035,4,20),mK); r.position.set(0,R,s*0.6); g.add(r);
    const n=new THREE.Mesh(new THREE.CylinderGeometry(0.11,0.11,0.24,8),mK); n.geometry.rotateX(Math.PI/2); n.position.set(0,R,s*0.62); g.add(n);
    const sh=new THREE.Shape([[0.45,0.62],[0.45,R+0.52],[-0.25,R+0.5],[-2.3,0.34],[-2.38,0.04],[-2.18,0],[-0.3,0.5]].map(q=>new THREE.Vector2(q[0],q[1])));
    const vg=new THREE.ExtrudeGeometry(sh,{depth:0.13,bevelEnabled:false}); vg.translate(0,0,s*0.28-0.065);
    const v=new THREE.Mesh(vg,mR); v.castShadow=v.receiveShadow=true; g.add(v);   // vangene
  });
  boks(0.14,0.14,1.3,mR,0,R,0);                                                               // akselen
  [[0.25,R+0.3],[-1.0,0.62],[-2.1,0.18]].forEach(([x,y])=>boks(0.2,0.16,0.56,mR,x,y,0));      // tverrstykkene
  const x0=0.15-L*0.4, yL=R+0.66;                                                             // løpet ligger i vangene, tappene litt foran akselen
  const lp=new THREE.Mesh(new THREE.CylinderGeometry(0.12,0.2,L,14),mL); lp.geometry.rotateZ(-Math.PI/2); lp.position.set(x0+L/2,yL,0); lp.castShadow=true; g.add(lp);
  const ring=(r,l,x)=>{ const o=new THREE.Mesh(new THREE.CylinderGeometry(r,r,l,14),mL); o.geometry.rotateZ(-Math.PI/2); o.position.set(x,yL,0); g.add(o); };
  ring(0.155,0.12,x0+L-0.08); ring(0.225,0.12,x0+0.06);
  const ku=new THREE.Mesh(new THREE.SphereGeometry(0.1,8,6),mL); ku.position.set(x0-0.1,yL,0); g.add(ku);   // kula bak
  return g;
}
// GLASSVERANDA (deler[].glass i husarket, PAG-1978): delens vegger står i glassfargen (datalag), her kommer rammen: stolper med
// stolpeavstand felt, losholt i hver etasje og under takfoten, og en tett brystning nederst i hver etasje. Kanter som står mot
// hovedkroppen (begge ender ≤ 0,3 m fra den) får ingen ramme. Som vinterhagene i src/19, men i husets nett (ingen nye tegnekall).
function bygGlass(b, h, bunn, legg){
  const G=b.glass, P=b.p, n=P.length, hk=(DATA.bygg.find(y=>y.id===b.del_av)||{}).p||[];
  const dSeg=(q,a,c)=>{ const dx=c[0]-a[0], dy=c[1]-a[1], L2=dx*dx+dy*dy||1, t=Math.max(0,Math.min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/L2)); return Math.hypot(q[0]-a[0]-t*dx,q[1]-a[1]-t*dy); };
  const dHk=q=>{ let m=Infinity; for(let k=0;k<hk.length;k++) m=Math.min(m,dSeg(q,hk[k],hk[(k+1)%hk.length])); return m; };
  const ramme=mat(G.ramme,false,null,{ds:true}), bryst=mat(G.bryst_farge,false,null,{ds:true});
  const cx=P.reduce((s,q)=>s+q[0],0)/n, cy=P.reduce((s,q)=>s+q[1],0)/n, H=h-bunn;
  const boks=(w,hh,t,x,y,z,ang,m)=>{ const o=new THREE.Mesh(new THREE.BoxGeometry(w,hh,t),m); o.position.set(x,z,-y); o.rotation.y=ang; o.castShadow=true; o.receiveShadow=true; legg(o); };
  for(let k=0;k<n;k++){ const a=P[k], c=P[(k+1)%n], dx=c[0]-a[0], dy=c[1]-a[1], L=Math.hypot(dx,dy);
    if(L<0.3 || (dHk(a)<=0.3 && dHk(c)<=0.3)) continue;
    let nx=dy/L, ny=-dx/L; if(nx*((a[0]+c[0])/2-cx)+ny*((a[1]+c[1])/2-cy)<0){ nx=-nx; ny=-ny; }
    const ang=Math.atan2(dy,dx), mx=(a[0]+c[0])/2+nx*0.03, my=(a[1]+c[1])/2+ny*0.03, m=Math.max(1,Math.round(L/Math.max(0.3,G.felt)));
    for(let j=0;j<=m;j++){ const s=j/m; boks(0.1,H,0.1, a[0]+dx*s+nx*0.03, a[1]+dy*s+ny*0.03, bunn+H/2, ang, ramme); }
    boks(L+0.1,0.14,0.12, mx,my, h-0.07, ang, ramme);                         // under takfoten
    const et=G.etasjer.slice().sort((p,q)=>p-q);
    G.etasjer.forEach(z0=>{ const z=bunn+z0; if(z>=h-0.3) return;
      boks(L+0.1,0.12,0.12, mx,my, z+0.06, ang, ramme);                        // svill / etasjeskille
      // tett etasje (glass.tett, PAG-1981): treverk i bryst_farge fra svillen til neste etasje (eller takfoten), ikke glass
      const tett=(G.tett||[]).some(t=>Math.abs(t-z0)<0.05), zn=et.find(e=>e>z0+0.05), zt=zn===undefined ? h : bunn+zn;
      if(tett){ const bh=Math.max(0.1,zt-z-0.12); boks(L,bh,0.07, mx,my, z+0.12+bh/2, ang, bryst); return; }
      if(G.brystning>0.05){ const bh=Math.min(G.brystning,h-z-0.2);
        boks(L,bh,0.07, mx,my, z+bh/2, ang, bryst); boks(L+0.1,0.08,0.14, mx,my, z+bh, ang, ramme); } });   // tett brystning + losholt
  }
}
function bygPlattform(Pl, fot, legg){
  const Z=z=>z-fot, minB=(a,c)=>{ let m=Infinity; const n=Math.max(1,Math.ceil(Math.hypot(c[0]-a[0],c[1]-a[1]))); for(let j=0;j<=n;j++) m=Math.min(m,bakke(a[0]+(c[0]-a[0])*j/n,a[1]+(c[1]-a[1])*j/n)); return m; };
  const P=Pl.p, n=P.length, cx=P.reduce((s,q)=>s+q[0],0)/n, cy=P.reduce((s,q)=>s+q[1],0)/n;
  let bunn=Infinity; for(let k=0;k<n;k++) bunn=Math.min(bunn, minB(P[k],P[(k+1)%n])); bunn-=0.3;
  // dekket står over terrengnettet (bakken + 3 cm i 2 m-ruter): høyeste bakke innenfor + 0,1 m, ellers ville gresset dekke det
  const over=(Q,z)=>{ let m=-Infinity; const xs=Q.map(q=>q[0]), ys=Q.map(q=>q[1]);
    for(let x=Math.min(...xs);x<=Math.max(...xs);x+=0.5) for(let y=Math.min(...ys);y<=Math.max(...ys);y+=0.5) if(iPoly([x,y],Q)) m=Math.max(m,bakke(x,y));
    return Math.max(z, m+0.1); };
  const zD=over(Pl.dekke_p, Pl.z), zS=Pl.stripe_p ? Math.min(zD-0.15, over(Pl.stripe_p, Pl.stripe.z)) : zD;
  const mSide=mat(Pl.side||[150,146,138],false,Pl.side_skygge,{stein:true});
  legg(prisme(Pl.dekke_p, Z(bunn), Z(zD), mat(Pl.dekke||[156,152,144],false), mSide));
  if(Pl.stripe_p) legg(prisme(Pl.stripe_p, Z(bunn), Z(zS), mat(Pl.stripe.farge||[98,88,76],false), mSide));
  Pl=Object.assign({}, Pl, {z:zD});
  const B=Pl.brystning;
  if(B){ const mB=mat(B.farge,false,B.skygge,{stein:true}), mT=mat(B.farge,false,B.skygge), mJ=mat(B.kjetting||[34,32,32],false), pi=B.pilar||{b:0.5,h:1.1,avstand:2.6};
    B.kanter.forEach(K=>{
      const a=K.fra, c=K.til, L=Math.hypot(c[0]-a[0],c[1]-a[1]), e=[(c[0]-a[0])/L,(c[1]-a[1])/L]; let ni=[-e[1],e[0]];
      if((cx-a[0])*ni[0]+(cy-a[1])*ni[1]<0) ni=[e[1],-e[0]];
      const deler=K.aapning ? [[0,K.aapning[0]],[K.aapning[1],L]] : [[0,L]];
      const Q=(s,d)=>[a[0]+e[0]*s+ni[0]*d, a[1]+e[1]*s+ni[1]*d];
      deler.forEach(([s0,s1])=>{ if(s1-s0<0.3) return;
        const zb=Z(minB(Q(s0,0),Q(s1,0))-0.3), zM=Pl.z+(K.h!=null?K.h:B.h);   // murens topp over dekket per kant; pilarene står på muren
        legg(prisme([Q(s0,0),Q(s1,0),Q(s1,B.b),Q(s0,B.b)], zb, Z(zM), mT, mB));
        const np=Math.max(1,Math.round((s1-s0)/pi.avstand)), topp=[];
        for(let k=0;k<=np;k++){ const s=s0+(s1-s0)*k/np, h=pi.b/2, sa=Math.max(0,s-h), sb=Math.min(L,s+h), d0=B.b/2-h, d1=B.b/2+h;
          legg(prisme([Q(sa,d0),Q(sb,d0),Q(sb,d1),Q(sa,d1)], zb, Z(zM+pi.h), mT, mB));
          const q=Q(s,B.b/2); topp.push([q[0], Z(zM+pi.h-0.18), -q[1]]); }
        for(let k=0;k<topp.length-1;k++){ const A=topp[k], C=topp[k+1], m=8; let f=A;   // kjettingen henger i en bue mellom pilarene
          for(let j=1;j<=m;j++){ const t=j/m, q=[A[0]+(C[0]-A[0])*t, A[1]+(C[1]-A[1])*t-(B.heng!=null?B.heng:0.28)*4*t*(1-t), A[2]+(C[2]-A[2])*t]; const st=strimmel(f,q,0.022,mJ); if(st) legg(st); f=q; } }
      });
    });
  }
  (Pl.benk||[]).forEach(K=>{ const g=new THREE.Group(), m=mat(K.farge||[176,58,44],false), l=K.l||1.8;
    const boks=(sx,sy,sz,x,y,z)=>{ const o=new THREE.Mesh(new THREE.BoxGeometry(sx,sy,sz),m); o.position.set(x,y,z); o.castShadow=true; g.add(o); };
    boks(l,0.06,0.42,0,0.45,0); boks(l,0.4,0.05,0,0.72,0.22);                                    // sete og rygg (lokal +z mot veggen)
    [-1,1].forEach(s=>{ boks(0.06,0.45,0.06,s*(l/2-0.12),0.22,-0.17); boks(0.06,0.9,0.06,s*(l/2-0.12),0.45,0.22); });
    const h=THREE.MathUtils.degToRad(K.retning); g.rotation.y=Math.PI/2-h;
    if(K.rygg){ const zl=new THREE.Vector3(0,0,1).applyEuler(g.rotation); if(zl.x*K.rygg[0]-zl.z*K.rygg[1]<0) g.rotation.y+=Math.PI; }
    g.position.set(K.xy[0], Z(Pl.z), -K.xy[1]); legg(g); });
  (Pl.kanoner||[]).forEach(K=>{ const g=bygKanon(Pl.kanon||{}); g.rotation.y=Math.PI/2-THREE.MathUtils.degToRad(K.retning);
    g.position.set(K.xy[0], Z(zS+0.05), -K.xy[1]); legg(g); });
}
const DEL_FOT=new Map();   // id -> foten huset står på (delene i et husark står på hovedkroppens, PAG-1892)
DATA.bygg.forEach((b,i)=>{
  const pts=b.p; if(pts.length<3 || b.skjul) return;
  const spesiell = !!(b.kirke || (b.deler && b.deler.length) || PORT_BYGG.has(i));
  const dim=!b.gml;
  const wall = b.vegg || (dim? [214,210,198] : [238,230,214]);
  const roof = b.tak || (dim? [196,170,160] : [232,124,104]);
  const grp = new THREE.Group();
  const toppVindu = (b.vind&&b.vind.length)||b.gml ? 0 : Math.round(b.h*2)/2;
  // husfoten (07.11, rettet 17:30 etter Vegars skjermbilder): huset står på bakken ved gata (veggen nærmest en vei), ikke på det
  // laveste punktet rundt det, så det aldri synker under gata. På den lave siden går veggen ned til bakken som grunnmur (grunn).
  // Egne grupper løftes som gruppe; i de sammenslåtte nettene er foten bakt inn i geometrien (så treff med musa stemmer), og
  // teksturen kjenner den (vekst og tegnede vinduer regnes fra foten)
  // en del av et husark (deler[], PAG-1892) står på hovedkroppens fot, ikke på sin egen gatefot
  // bunn (deler[].bunn, PAG-1974): en del som henger over foten (karnapp på konsoll) har vegger fra fot + bunn og ingen grunnmur
  const bunn = (b.del_av && b.bunn>0) ? b.bunn : 0;
  const fot = b.fot!=null ? b.fot : (b.del_av && DEL_FOT.has(b.del_av)) ? DEL_FOT.get(b.del_av) : gateFot(pts), grunn = bunn>0 ? 0 : Math.max(0, fot - bakkeFot(pts)), fotM = new THREE.Matrix4().makeTranslation(0, fot, 0);
  if(b.id) DEL_FOT.set(b.id, fot);
  const legg = spesiell ? (o=>grp.add(o)) : (o=>samleObjekt(o, fotM, i, toppVindu));
  // fot per fasade (PAG-1778, Vegar 22.11: «tre steg på trappen, ikke 10-ish»): i husarket er z over bakken foran fasaden, men huset
  // står på én fot (gatefoten, den høyeste gata). b.fasade_grunn = [[ax,ay,bx,by,nx,ny]] er de leste fasadene (datalag); bakken foran
  // hver (median langs vegglinja, 0,3 m ut) minus foten løfter eller senker elementene, trappene, rampene og feltene som står i den
  const FG = (b.fasade_grunn && BK) ? b.fasade_grunn.map(([ax,ay,bx,by,nx,ny])=>{ const L=Math.hypot(bx-ax,by-ay)||1, n=Math.max(1,Math.ceil(L/0.5)), v=[];
    for(let j=0;j<=n;j++) v.push(bakke(ax+(bx-ax)*j/n+nx*0.3, ay+(by-ay)*j/n+ny*0.3)); v.sort((p,q)=>p-q);
    return {ax, ay, ex:(bx-ax)/L, ey:(by-ay)/L, L, nx, ny, o:v[v.length>>1]-fot}; }) : null;
  const fasOff=(x,y)=>{ if(!FG) return 0; let o=0, bd=1.2; for(const f of FG){ const dx=x-f.ax, dy=y-f.ay, t=dx*f.ex+dy*f.ey, d=Math.abs(dx*f.nx+dy*f.ny);
    if(t<-0.6 || t>f.L+0.6 || d>=bd) continue; bd=d; o=f.o; } return o; };
  const shape = polyShape(pts);
  (b.ph||[]).forEach(r=>{ if(r.length>2) shape.holes.push(new THREE.Path(r.map(V))); });
  const h = (b.kirke || b.fort) ? 0.01 : b.h;   // kirka: formen tegnes av bygKirke (src/06); fort: ringmuren tegnes under (Isegran); h/tak2 er silhuetten kontrolløren registrerer mot
  if(!b.fort){            // fort (Isegran): ingen husboks/grunnmur — ringmuren under tegner hele bygget
  const eg = new THREE.ExtrudeGeometry(shape,{depth:h+grunn-bunn,bevelEnabled:false});
  eg.rotateX(-Math.PI/2); if(grunn>0) eg.translate(0,-grunn,0);   // grunnmuren under foten (lp.y < 0: sokkeltonen i src/05)
  if(bunn>0) eg.translate(0,bunn,0);   // undersiden av en hengende del i veggfargen (lokket er gruppe 0)
  const walls = new THREE.Mesh(eg,[bunn>0 ? mat(wall,dim,b.veggs,{tegl:!!b.vegg_tegl||(TEKSTUR&&!!b.vegg_tegl_lest),panel:TEKSTUR&&!!b.vegg_panel,puss:TEKSTUR&&!!b.vegg_puss}) : mat(roof,dim,b.taks),mat(wall,dim,b.veggs,{tegl:!!b.vegg_tegl||(TEKSTUR&&!!b.vegg_tegl_lest),panel:TEKSTUR&&!!b.vegg_panel,puss:TEKSTUR&&!!b.vegg_puss})]); // [tak/topp, sider]; tegnede vinduer styres av aTopp
  if(spesiell){ const k=eg.getAttribute('position').count; eg.setAttribute('aTopp', new THREE.BufferAttribute(new Float32Array(k).fill(toppVindu),1)); }   // egne grupper: tegnede vinduer via attributt, løft via gruppa (aBygg=0)
  walls.castShadow=true; walls.receiveShadow=true; legg(walls);
  if(b.glass && !dim) bygGlass(b, h, bunn, legg);   // glassveranda (deler[].glass, PAG-1978)
  }
  // sokkel / natursteinsetasje i egen farge (tegningen og Street View viser «rød tegl over grå natursteinsetasje»); type naturstein
  // gir steinmønster (src/05, avvik A10). Sokkelen står 3 cm ut og vinduene 5 cm, så vinduene i sokkelen synes; den løftes med huset.
  if(b.sokkel && b.sokkel.h>0.2 && !dim){
    // sokkelen går ned til bakken: under foten er grunnmuren sokkelen, ikke en glatt flate i veggfargen (PAG-1738, Provianthuset:
    // «grå/blågrønn skrå flate langs huset» var grunnmuren under foten på den lave siden)
    const sg=new THREE.ExtrudeGeometry(polyShape(utvidPoly(pts,0.03)),{depth:Math.min(b.sokkel.h,h-0.05)+grunn,bevelEnabled:false}); sg.rotateX(-Math.PI/2); if(grunn>0) sg.translate(0,-grunn,0);
    const sm=new THREE.Mesh(sg,[mat(roof,dim,b.taks),mat(b.sokkel.farge,dim,b.sokkel.skygge,{stein:b.sokkel.type==='naturstein'})]); sm.receiveShadow=true; legg(sm);
  }
  // gesims: lyst bånd under takfoten, 6 cm ut fra veggen (Kasernen: okergul gesims på fotoene og illustrasjonene, b.gesims fra verktoy/kaserna.py)
  if(b.gesims && !dim && !b.kirke){
    const G=b.gesims, gh=Math.min(G.h||0.35,h*0.2);
    // gesims.kanter (fredag-3, datalag.gesims_kanter): stykker langs takfoten, delt ved fløyer gjennom taket og uten gavlene, i stedet for
    // ringen. Høyden viker for vinduene og dørene på stykket; er det under 10 cm igjen, tegnes stykket ikke (window.__gesimsUt)
    if(G.kanter){ G.kanter.forEach(([ax,ay,bx,by,nx,ny])=>{ const L=Math.hypot(bx-ax,by-ay), ex=(bx-ax)/L, ey=(by-ay)/L;
      let topp=-Infinity; (b.vind||[]).forEach(v=>{ const t=(v[0]-ax)*ex+(v[1]-ay)*ey, d=Math.abs((v[0]-ax)*nx+(v[1]-ay)*ny); if(d<0.4 && t>-v[7]/2 && t<L+v[7]/2){ const o=v[2]+v[8]/2+fasOff(v[0],v[1]); if(v[2]+fasOff(v[0],v[1])<h) topp=Math.max(topp,o); } });
      const zt=h-0.03-0.06*(b.th||0.82), g1=Math.min(gh, zt-0.02-topp); if(g1<0.1){ (window.__gesimsUt=window.__gesimsUt||[]).push({id:b.id,L:+L.toFixed(1),igjen:+g1.toFixed(2)}); return; }
      const Q=(x,y,o)=>[x+nx*o,y+ny*o], gk=new THREE.ExtrudeGeometry(polyShape([Q(ax,ay,-0.05),Q(bx,by,-0.05),Q(bx,by,0.06),Q(ax,ay,0.06)]),{depth:g1,bevelEnabled:false});
      gk.rotateX(-Math.PI/2); gk.translate(0,zt-g1,0);
      const km=new THREE.Mesh(gk,mat(G.farge||wall,dim,G.skygge||null,{ds:true,tegl:!!b.vegg_tegl||(TEKSTUR&&!!b.vegg_tegl_lest)})); km.castShadow=km.receiveShadow=true; legg(km); }); }
    else {
    const sh=polyShape(utvidPoly(pts,0.06)); sh.holes.push(new THREE.Path(utvidPoly(pts,-0.05).map(V).reverse()));
    const gg=new THREE.ExtrudeGeometry(sh,{depth:gh,bevelEnabled:false}); gg.rotateX(-Math.PI/2); gg.translate(0,h-gh-0.02,0);
    const gm=new THREE.Mesh(gg,[mat(G.farge,dim,G.skygge),mat(G.farge,dim,G.skygge)]); gm.castShadow=true; gm.receiveShadow=true; legg(gm);
    }
  }
  // bånd/gesims mellom etasjer (husark PAG-1724): b.baand = [{z, h, farge, ut}] — en list rundt huset i høyde z (over foten), ut fra veggen
  // bånd per fasade (PAG-1986): B.a, B.b (og B.n, normalen ut) gir et stykke langs én kant i stedet for ringen, forlenget ut i hver ende
  if(b.baand && !dim && !b.kirke) b.baand.forEach(B=>{
    const bh=B.h||0.2, ut=B.ut||0.06;
    let sh;
    if(B.a && B.b){ const L=Math.hypot(B.b[0]-B.a[0],B.b[1]-B.a[1]); if(L<0.05) return; const ex=(B.b[0]-B.a[0])/L, ey=(B.b[1]-B.a[1])/L;
      let nx=ey, ny=-ex; if(B.n){ nx=B.n[0]; ny=B.n[1]; } else if(iPoly([(B.a[0]+B.b[0])/2+nx*0.2,(B.a[1]+B.b[1])/2+ny*0.2],pts)){ nx=-nx; ny=-ny; }
      const Q=(q,s,o)=>[q[0]+ex*s+nx*o, q[1]+ey*s+ny*o];
      sh=polyShape([Q(B.a,-ut,-0.05),Q(B.b,ut,-0.05),Q(B.b,ut,ut),Q(B.a,-ut,ut)]); }
    else { sh=polyShape(utvidPoly(pts,ut)); sh.holes.push(new THREE.Path(utvidPoly(pts,-0.05).map(V).reverse())); }
    const gg=new THREE.ExtrudeGeometry(sh,{depth:bh,bevelEnabled:false}); gg.rotateX(-Math.PI/2); gg.translate(0,B.z,0);
    const gm=new THREE.Mesh(gg,mat(B.farge||[242,243,240],dim,null,{ds:true})); gm.castShadow=gm.receiveShadow=true; legg(gm);
  });
  // fasadefelt og tegn (husark PAG-1758): flater i fasadens plan, 3,5 cm ut, i egen farge (gul teglgavl, teglbånd, gjenmurte vinduer,
  // jernankre som tall og monogram). datalag.husark_veggfelt har gjort dem til flater uten overlapp; i husets nett: ingen nye tegnekall
  if(b.fasadefelt && !dim && !b.kirke) b.fasadefelt.forEach(F=>{
    const v2=F.ytre.map(q=>new THREE.Vector2(q[0],q[1])), h2=(F.hull||[]).map(r=>r.map(q=>new THREE.Vector2(q[0],q[1])));
    const alle=v2.concat(...h2), tri=THREE.ShapeUtils.triangulateShape(v2,h2), pos=[];
    const P=q=>[F.a[0]+F.e[0]*q.x+F.n[0]*F.ut, q.y, -(F.a[1]+F.e[1]*q.x+F.n[1]*F.ut)];
    tri.forEach(t=>t.forEach(k=>pos.push(...P(alle[k]))));
    const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.computeVertexNormals();
    const m=new THREE.Mesh(g,mat(F.farge,dim,null,{ds:true, tegl:!!F.tegl})); m.receiveShadow=true; legg(m);   // murstein (PAG-1756) i teglfeltene
  });
  // plattform foran huset (husark PAG-1758: Provianthusets kanonplattform): dekke, senket stripe, brystning med pilarer og kjetting,
  // benk og kanoner. Høydene i arket er over kartets nullplan; husets nett løfter med foten, så den trekkes fra
  if(b.plattform && !dim) bygPlattform(b.plattform, fot, legg);
  // tak: én saltak-prisme per rektangel i bygget (L, T og U får riktige møner)
  if (b.tak2 && !b.kirke && !b.fort){
    // felles tak for husrekka (beregnet i etter/10_tak.py): flater + gavler/brannmurer
    const SLOPE=b.th||0.82; const pos=[];   // takhelning per hus (th) fra Kartverkets høydemodell der den er målt 
    b.tak2.forEach(f0=>{
      // hver takflate utvides 6 cm i sitt eget plan, så nabotak i en rekke overlapper og ingen lyse sprekker vises langs møner og grenser
      const f=utvidFlate(f0,0.06);
      const v2=f.map(q=>new THREE.Vector2(q[0],q[1])); const tri=THREE.ShapeUtils.triangulateShape(v2,[]);
      tri.forEach(t=>{ const P=t.map(k=>{const q=f[k]; return new THREE.Vector3(q[0], h+q[2]*SLOPE, -q[1]);}); const nrm=new THREE.Vector3().subVectors(P[1],P[0]).cross(new THREE.Vector3().subVectors(P[2],P[0])); if(nrm.y<0) P.reverse(); P.forEach(v=>pos.push(v.x,v.y,v.z)); });
    });
    // takutstikk (19.12.2026, Vegar etter Rosinggården-prøven: fra gata sto huset som en kasse med flat topp): hver takflate fortsetter TAK_UT m ut over veggen langs takfoten, i flatens eget fall, med en mørk takkant ytterst. Alle hus med tak2; flate tak får ingen. ?utstikk=0 slår det av
    const kant=[], und=[];   // und = undersiden av utstikket (gesimskassa): vannrett fra veggen ut til takkanten, så utstikket synes nedenfra gata
    if(TAK_UT>0) b.tak2.forEach(f=>{ const n=f.length; let tm=0, vm=null; f.forEach(q=>{ if(q[2]>tm){ tm=q[2]; vm=q; } }); if(tm<0.3) return;
      for(let k=0;k<n;k++){ const a=f[k], c=f[(k+1)%n]; if(a[2]>0.03 || c[2]>0.03) continue; const ex=c[0]-a[0], ey=c[1]-a[1], L=Math.hypot(ex,ey); if(L<0.6) continue;
        let nx=ey/L, ny=-ex/L; const dm=(vm[0]-a[0])*nx+(vm[1]-a[1])*ny; if(dm>0){ nx=-nx; ny=-ny; } const d=Math.abs(dm); if(d<0.3) continue;
        const fall=Math.min(0.28, TAK_UT*tm/d*SLOPE), ux=ex/L*TAK_UT, uy=ey/L*TAK_UT;
        const A=[a[0]-ux,a[1]-uy], C=[c[0]+ux,c[1]+uy], A2=[A[0]+nx*TAK_UT,A[1]+ny*TAK_UT], C2=[C[0]+nx*TAK_UT,C[1]+ny*TAK_UT], z0=h+0.01, z1=h-fall;
        const Q=[[A[0],z0,-A[1]],[C[0],z0,-C[1]],[C2[0],z1,-C2[1]],[A2[0],z1,-A2[1]]];
        [[0,1,2],[0,2,3]].forEach(t=>{ const p=Q[t[0]], q=Q[t[1]], r=Q[t[2]]; const opp=((q[2]-p[2])*(r[0]-p[0])-(q[0]-p[0])*(r[2]-p[2]))>=0; (opp ? [p,q,r] : [p,r,q]).forEach(v=>pos.push(v[0],v[1],v[2])); });
        const K=0.2; kant.push(A2[0],z1,-A2[1], C2[0],z1,-C2[1], C2[0],z1-K,-C2[1],  A2[0],z1,-A2[1], C2[0],z1-K,-C2[1], A2[0],z1-K,-A2[1]);
        und.push(A[0],z1-K,-A[1], C[0],z1-K,-C[1], C2[0],z1-K,-C2[1],  A[0],z1-K,-A[1], C2[0],z1-K,-C2[1], A2[0],z1-K,-A2[1]); } });
    const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.computeVertexNormals();
    const rm=new THREE.Mesh(g,mat(roof,dim,b.taks,{ds:true, forv:!!b.tak_forvitret})); rm.castShadow=rm.receiveShadow=true; legg(rm); if(kant.length){ const kg=new THREE.BufferGeometry(); kg.setAttribute('position',new THREE.Float32BufferAttribute(kant,3)); kg.computeVertexNormals(); const km=new THREE.Mesh(kg,mat(Array.from(roof).slice(0,3).map(v=>Math.round(v*0.6)),dim,null,{ds:true})); km.castShadow=true; legg(km); }   // takkanten (vindskia langs takfoten)
    if(und.length && Array.isArray(wall)){ const ug=new THREE.BufferGeometry(); ug.setAttribute('position',new THREE.Float32BufferAttribute(und,3)); ug.computeVertexNormals(); const um=new THREE.Mesh(ug,mat(wall.slice(0,3).map(v=>Math.round(v*0.74)),dim,null,{ds:true})); legg(um); }   // undersiden i veggens farge, mørkere (skygge)
    if (b.gavl2 && b.gavl2.length){
      const gp=[];
      b.gavl2.forEach(pl=>{ for(let k=0;k<pl.length-1;k++){ const a=pl[k], c=pl[k+1]; const za=h+a[2]*SLOPE, zc=h+c[2]*SLOPE;
        if(za-h<0.02 && zc-h<0.02) continue;
        gp.push(a[0],h,-a[1], c[0],h,-c[1], c[0],zc,-c[1],  a[0],h,-a[1], c[0],zc,-c[1], a[0],za,-a[1]); } });
      const gg=new THREE.BufferGeometry(); gg.setAttribute('position',new THREE.Float32BufferAttribute(gp,3)); gg.computeVertexNormals();
      const gm=new THREE.Mesh(gg,mat(b.glass ? b.glass.bryst_farge : wall,dim,b.glass ? null : b.veggs,{ds:true, tegl:!!b.vegg_tegl})); gm.castShadow=gm.receiveShadow=true; legg(gm);   // glassveranda: gavlen over glasset i treverket (PAG-1978)
    }
  } else if (b.sk && !b.flatt && !b.kirke){
    const SLOPE=b.th||0.82, CAP=7.5*(b.th||0.82)/0.82; const pos=[];
    b.sk.forEach(f=>{
      const v2=f.map(q=>new THREE.Vector2(q[0],q[1])); let tri=THREE.ShapeUtils.triangulateShape(v2,[]); if(tri.length<f.length-2){ tri=[]; for(let j=1;j<f.length-1;j++) tri.push([0,j,j+1]); }
      tri.forEach(t=>{ const P=t.map(k=>{const q=f[k]; return new THREE.Vector3(q[0], h+Math.min(q[2]*SLOPE,CAP), -q[1]);}); const nrm=new THREE.Vector3().subVectors(P[1],P[0]).cross(new THREE.Vector3().subVectors(P[2],P[0])); if(nrm.y<0) P.reverse(); P.forEach(v=>pos.push(v.x,v.y,v.z)); });
    });
    const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.computeVertexNormals();
    const rm=new THREE.Mesh(g,mat(roof,dim,b.taks,{ds:true})); rm.castShadow=rm.receiveShadow=true; legg(rm);
  }
  let rects = (b.sk||b.tak2||b.flatt||b.kirke) ? [] : (b.tk && b.tk.length) ? b.tk.filter((r,k)=>k===0 || Math.min(r[2],r[3])>=4.5).slice(0,3) : (b.rf>0.78 ? [[b.r[0],b.r[1],b.r[2],b.r[3],b.r[4]]] : []);
  rects.forEach(([rx,ry,rw,rh,ang])=>{
    const long=Math.max(rw,rh), short=Math.min(rw,rh);
    if (short<2.5 || short>24) return;
    const rise=Math.min(short*0.48,7.5)*(b.th||0.82)/0.82;
    const a = THREE.MathUtils.degToRad(ang) + (rw<rh? Math.PI/2:0);
    const L=long/2+0.25, S=short/2+0.35;
    const geo=new THREE.BufferGeometry();
    const v=[-L,0,-S, L,0,-S, L,0,S, -L,0,S, -L,rise,0, L,rise,0];
    geo.setAttribute('position',new THREE.Float32BufferAttribute(v,3)); geo.setIndex([0,1,5, 0,5,4, 3,4,5, 3,5,2, 0,4,3, 1,2,5]); geo.computeVertexNormals(); geo.addGroup(0,12,0); geo.addGroup(12,6,1);
    const rm=new THREE.Mesh(geo,[mat(roof,dim,b.taks,{ds:true}),mat(wall,dim,b.veggs,{ds:true})]); rm.castShadow=true; rm.receiveShadow=true;
    rm.position.set(rx,h,-ry); rm.rotation.y=a; legg(rm);
  });
  if (b.kirke) bygKirke(b.kirke, grp);
  // bygningsdeler (eldre vei)
  (b.kirke?[]:(b.deler||[])).forEach(dp=>{
    if(dp.form==='taarn'){ bygTaarn(dp, grp); return; }
    const sh=polyShape(dp.p); const mh=dp.mh||0; let top=dp.h, rh=0;
    if (dp.roof==='pyramidal'){ rh = (top-mh)<=6 ? (top-mh) : Math.min(5,(top-mh)*0.3); } else if (dp.roof==='gabled'){ rh=5; }
    const wallTop=top-rh;
    const white=[244,242,236], copper=[122,172,142], slate=[132,134,142];
    if (wallTop-mh>0.3){
      const eg=new THREE.ExtrudeGeometry(sh,{depth:wallTop-mh,bevelEnabled:false}); eg.rotateX(-Math.PI/2); eg.translate(0,mh,0);
      const m=new THREE.Mesh(eg,[mat(dp.tak||(dp.roof==='gabled'?slate:copper),false),mat(dp.vegg||white,false)]); m.castShadow=m.receiveShadow=true; grp.add(m);
    }
    if (dp.roof==='pyramidal'){
      const c=dp.p.reduce((a,q)=>[a[0]+q[0]/dp.p.length,a[1]+q[1]/dp.p.length],[0,0]);
      const pos=[], idx=[]; dp.p.forEach(q=>pos.push(q[0],wallTop,-q[1])); pos.push(c[0],top,-c[1]); const n=dp.p.length;
      for(let k=0;k<n;k++) idx.push(k,(k+1)%n,n);
      const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.setIndex(idx); g.computeVertexNormals();
      const m=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:new THREE.Color(dp.tak?`rgb(${dp.tak})`:'rgb(122,172,142)'),side:THREE.DoubleSide,flatShading:true})); m.castShadow=true; grp.add(m);
    } else if (dp.roof==='gabled'){
      const P2=dp.p; let best=0,ang=0; for(let k=0;k<P2.length;k++){const q=P2[k],w=P2[(k+1)%P2.length];const l=Math.hypot(w[0]-q[0],w[1]-q[1]); if(l>best){best=l;ang=Math.atan2(w[1]-q[1],w[0]-q[0]);}}
      // bredde = utstrekning vinkelrett på lengste kant
      const ca=Math.cos(ang), sa=Math.sin(ang); let mn=[1e9,1e9],mx=[-1e9,-1e9];
      P2.forEach(q=>{const u=q[0]*ca+q[1]*sa, v=-q[0]*sa+q[1]*ca; mn=[Math.min(mn[0],u),Math.min(mn[1],v)]; mx=[Math.max(mx[0],u),Math.max(mx[1],v)];});
      const L=(mx[0]-mn[0])/2, S=(mx[1]-mn[1])/2, cu=(mx[0]+mn[0])/2, cv=(mx[1]+mn[1])/2; const rise=rh;
      const geo=new THREE.BufferGeometry(); geo.setAttribute('position',new THREE.Float32BufferAttribute([-L,0,-S, L,0,-S, L,0,S, -L,0,S, -L,rise,0, L,rise,0],3)); geo.setIndex([0,1,5, 0,5,4, 3,4,5, 3,5,2, 0,4,3, 1,2,5]); geo.computeVertexNormals();
      const m=new THREE.Mesh(geo,mat([132,134,142],false)); m.castShadow=true; m.position.set(cu*ca-cv*sa, wallTop-rise*0.0, -(cu*sa+cv*ca)); m.rotation.y=ang; m.position.y=wallTop; grp.add(m);
    }
  });
  // piper på mønet (posisjoner fra etter/40_detaljer_piper.py)
  if(b.piper && !dim && !b.fort){ b.piper.forEach(([x,y,z,ang,pf])=>{
    const r=THREE.MathUtils.degToRad(ang);
    const pm=new THREE.Mesh(PIPE_GEO, pf?mat(pf,false):mat([204,98,82],false,[150,76,64])); pm.position.set(x,z-0.3,-y); pm.rotation.y=r; pm.castShadow=true; legg(pm);
    const ck=new THREE.Mesh(KAPP_GEO, mat([74,68,66],false)); ck.position.set(x,z+1.48,-y); ck.rotation.y=r; legg(ck);
  }); }
  // takarker (antall og fordeling fra tegningene): front i veggfarge, saltak i takfarge; tf = arkens egen takfarge (PAG-1980, kobber på Voldgt. 11)
  if(b.arker && !dim) b.arker.forEach(([x,y,z,nx,ny,bw,hb,af,tf])=>{
    const D=1.9, ang=Math.atan2(ny,nx);
    const g=new THREE.Group(); g.position.set(x,z-0.25,-y); g.rotation.y=ang;
    const kropp=new THREE.Mesh(new THREE.BoxGeometry(D,hb+0.25,bw), mat(af||wall,dim,af?null:b.veggs));   // af: arkens egen farge (husark PAG-1756)
    kropp.position.set(-D/2,(hb+0.25)/2,0); kropp.castShadow=true; g.add(kropp);   // PAG-1756 retting: kommentaren over slukte denne linja i cfeb86a, så ingen ark i byen fikk kropp
    if(af){   // husarkets ark (Tøihuset, Vegars foto 1): liggende vindu i fronten, mørkt glass i hvit karm med midtpost
      const gw=bw*0.7, gh=Math.min(hb*0.38,gw*0.36), gy=0.25+hb*0.42;
      const gl=new THREE.Mesh(new THREE.BoxGeometry(0.04,gh,gw), mat([54,58,66],dim)); gl.position.set(0.005,gy,0); g.add(gl);
      const po=new THREE.Mesh(new THREE.BoxGeometry(0.05,gh,0.045), mat(af,dim)); po.position.set(0.012,gy,0); g.add(po); }
    const rr=bw*0.55; const tg=new THREE.BufferGeometry();
    const H=hb+0.25, r0=-bw/2-0.08, r1=bw/2+0.08, xf=0.12, xb=-D;
    tg.setAttribute('position',new THREE.Float32BufferAttribute([xf,H,r0, xf,H+rr,0, xb,H+rr,0,  xf,H,r0, xb,H+rr,0, xb,H,r0,  xf,H,r1, xb,H,r1, xb,H+rr,0,  xf,H,r1, xb,H+rr,0, xf,H+rr,0],3));
    tg.computeVertexNormals();
    const tk=new THREE.Mesh(tg, mat(tf||roof,dim,tf?null:b.taks,{ds:true})); tk.castShadow=true; g.add(tk);
    const gv=new THREE.BufferGeometry(); gv.setAttribute('position',new THREE.Float32BufferAttribute([0,H,-bw/2, 0,H,bw/2, 0,H+rr*0.98,0],3)); gv.computeVertexNormals();
    g.add(new THREE.Mesh(gv, mat(af||wall,dim,af?null:b.veggs,{ds:true})));
    legg(g);
  });
  // gavlvindu i gavl-arker (bw>=2.0 && hb>=1.5): bare villa bnr-13415889s midtgavl treffer (de andre vide arkene har hb<=1.17).
  // render-only, rører ikke data/regel 39. Vegar 10.11: «3. ark = gavl med vindu midt på taket».
  if(b.arker && !dim) b.arker.forEach(([x,y,z,nx,ny,bw,hb])=>{
    if(bw<2.0 || hb<1.5) return;
    const ang=Math.atan2(ny,nx), H=hb+0.25;
    const g=new THREE.Group(); g.position.set(x,z-0.25,-y); g.rotation.y=ang;
    const vg=new THREE.Mesh(new THREE.PlaneGeometry(0.62,0.82), mat([58,64,74],false));
    vg.position.set(0.06, H+0.45, 0); vg.rotation.y=Math.PI/2; g.add(vg);   // gavltrekantens front (lokal x=0), vendt utover
    legg(g);
  });
  // ark/frontispis som bryter taklinja (husark PAG-1724): b.frontispiser = [{a, b (frontens ender på veggen), n (utover), z0 (takfoten),
  // vegg_h (frontveggen over takfoten), reis (gavltrekantens høyde), dyp (inn i taket), gavl (trekantens farge)}]. Fronten står i veggflukt,
  // med egen saltak bakover til hovedtaket; gavltrekanten i egen farge med en list under. Vinduene i arken ligger i b.vind (instansert).
  if(b.frontispiser && !dim) b.frontispiser.forEach(F=>{
    const [ax,ay]=F.a, [bx,by]=F.b, nx=F.n[0], ny=F.n[1], o=0.02, z0=F.z0, z1=z0+F.vegg_h, z2=z1+F.reis, D=F.dyp, oh=0.25;
    const mx=(ax+bx)/2, my=(ay+by)/2, L=Math.hypot(bx-ax,by-ay), ex=(bx-ax)/L, ey=(by-ay)/L;
    const P=(x,y,z)=>[x,z,-y], quad=(p,q,r,s2)=>[...p,...q,...r, ...p,...r,...s2], tri=(p,q,r)=>[...p,...q,...r];
    const A0=P(ax+nx*o,ay+ny*o,z0-0.1), B0=P(bx+nx*o,by+ny*o,z0-0.1), A1=P(ax+nx*o,ay+ny*o,z1), B1=P(bx+nx*o,by+ny*o,z1), T=P(mx+nx*o,my+ny*o,z2);
    const Ab=P(ax-nx*D,ay-ny*D,z0-0.1), Bb=P(bx-nx*D,by-ny*D,z0-0.1), Ab1=P(ax-nx*D,ay-ny*D,z1), Bb1=P(bx-nx*D,by-ny*D,z1);
    const flate=(pos,c)=>{ const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.computeVertexNormals();
      const m=new THREE.Mesh(g,c); m.castShadow=m.receiveShadow=true; legg(m); };
    const mv=mat(F.vegg||wall,dim,F.vegg?null:b.veggs,{ds:true}), mg=mat(F.gavl||[244,244,240],dim,null,{ds:true}), mr=mat(F.tak||roof,dim,F.tak?null:b.taks,{ds:true});   // F.tak/F.vegg: arkens egne farger (PAG-1986)
    if(F.gjennom){
      // FLØY GJENNOM TAKET (deler-16122026, Marketenteriet): murt gavl i fasadelivet. Fronten er ÉN flate fra under bakken til spissen
      // i veggens stoff (tegl som veggen), uten list og uten kant ved hovedtakfoten (datalag klipper hovedtakets takfot foran fløyen).
      // Vangene går fra hovedtakfoten til fløyens takfot bak til F.dyp; bak lukkes fløyen med en gavltrekant (synes bare der
      // spissen står over hovedmønet). Saltaket går inn til F.dyp, der mønet møter hovedtakets flate.
      const mt=mat(F.vegg||wall,dim,F.vegg?null:b.veggs,{ds:true,tegl:!!b.vegg_tegl||(TEKSTUR&&!!b.vegg_tegl_lest)}), zb=-grunn-0.3;
      const G0=P(ax+nx*o,ay+ny*o,zb), H0=P(bx+nx*o,by+ny*o,zb), Tb=P(mx-nx*D,my-ny*D,z2);
      flate([...quad(G0,H0,B1,A1), ...tri(A1,B1,T)], mt);                                  // fronten: bakke -> takfot -> spiss, én flate
      flate([...quad(A0,Ab,Ab1,A1), ...quad(B0,Bb,Bb1,B1), ...tri(Ab1,Bb1,Tb)], mt);        // vangene og gavlen bak
    } else {
    flate([...quad(A0,B0,B1,A1), ...quad(A0,Ab,Ab1,A1), ...quad(B0,Bb,Bb1,B1)], mv);   // frontveggen og vangene (bak i taket)
    flate(tri(A1,B1,T), mg);                                                           // gavltrekanten
    const lh=0.16, lu=0.1, l0=P(ax+nx*(o+lu)-ex*0.1,ay+ny*(o+lu)-ey*0.1,z1-lh), l1=P(bx+nx*(o+lu)+ex*0.1,by+ny*(o+lu)+ey*0.1,z1-lh),
      l2=P(bx+nx*(o+lu)+ex*0.1,by+ny*(o+lu)+ey*0.1,z1), l3=P(ax+nx*(o+lu)-ex*0.1,ay+ny*(o+lu)-ey*0.1,z1);
    flate([...quad(l0,l1,l2,l3), ...quad(l3,l2,B1,A1)], mg);                             // listen under trekanten (front og overside)
    }
    const k=(x,y,z)=>P(x+nx*oh,y+ny*oh,z), Ra=k(ax-ex*0.15,ay-ey*0.15,z1-0.05), Rb=k(bx+ex*0.15,by+ey*0.15,z1-0.05), Rt=k(mx,my,z2+0.12);
    const Rab=P(ax-ex*0.15-nx*D,ay-ey*0.15-ny*D,z1-0.05), Rbb=P(bx+ex*0.15-nx*D,by+ey*0.15-ny*D,z1-0.05), Rtb=P(mx-nx*D,my-ny*D,z2+0.12);
    flate([...quad(Ra,Rab,Rtb,Rt), ...quad(Rt,Rtb,Rbb,Rb)], mr);                        // saltaket bakover inn i hovedtaket
  });
  // utvendig trapp med rekkverk til en dør (husark PAG-1724): b.trapper = [{x, y (midt foran døra, på veggen), n (utover), b (bredde),
  // h (dørterskelen over foten), dyp, trinn, farge, skygge, stein, rekkverk ([r,g,b] eller null)}]. Trinnene går ned til terrenget (grunnmuren tar resten).
  if(b.trapper && !dim) b.trapper.forEach(T=>{
    // PAG-1769: trapp uten høyde tegnes ikke (h <= 0 hang kartet i BoxGeometry, Voldgaten 2); maks 40 trinn.
    // PAG-1778: trinnene teller fra bakken foran døra, ikke fra husets fot. Terskelen er T.h over fasadens bakke (fasOff); stigningen
    // er T.h/T.trinn når trinnene er talt i fotoet, ellers 0,17 m. Vegar 22.11: Bullgården har tre trinn, kartet tegnet ti
    const [nx,ny]=T.n, ex=ny, ey=-nx, terskel=T.h+fasOff(T.x,T.y), ms=mat(T.farge,dim,T.skygge||null,{stein:!!T.stein});
    const stig=T.trinn>0 ? T.h/T.trinn : 0.17, td=T.trinn>0 ? T.dyp/T.trinn : (T.dyp>0 ? T.dyp/Math.max(1,Math.round(T.h/0.17)) : 0.3);
    const g=bakke(T.x+nx*T.dyp, T.y+ny*T.dyp)-fot, rise=terskel-g;   // bakken der trappa slutter, over foten
    if(!(T.h>0) || !(rise>0.05) || !(stig>0.03) || !(td>0.05) || !(T.b>0)) return;
    const n=Math.min(40, Math.max(1, Math.round(rise/stig))), dyp=td*n;
    for(let j=0;j<n;j++){ const top=g+rise*(n-j)/n, bunn=g-0.3, gm=new THREE.BoxGeometry(T.b, top-bunn, td*(j+1));
      const m=new THREE.Mesh(gm,ms); const d=td*(j+1)/2+0.03;
      m.position.set(T.x+nx*d, (top+bunn)/2, -(T.y+ny*d)); m.rotation.y=Math.atan2(nx,-ny); m.castShadow=m.receiveShadow=true; legg(m); }
    if(T.rekkverk){ const mj=mat(T.rekkverk,dim,null,{ds:true}), RH=0.9, t=0.04, nede=g+rise/n;
      [-1,1].forEach(s2=>{ const sx=T.x+ex*s2*(T.b/2-0.06), sy=T.y+ey*s2*(T.b/2-0.06);
        const p0=new THREE.Vector3(sx+nx*0.1, terskel+RH, -(sy+ny*0.1)), p1=new THREE.Vector3(sx+nx*dyp, nede+RH, -(sy+ny*dyp));
        const stang=(p,q)=>{ const L=p.distanceTo(q), gs=new THREE.BoxGeometry(t,t,L); const m=new THREE.Mesh(gs,mj); m.position.copy(p).add(q).multiplyScalar(0.5); m.lookAt(q); m.castShadow=true; legg(m); };
        stang(p0,p1); stang(p1, p1.clone().setY(nede)); stang(p0, p0.clone().setY(terskel)); }); }
  });
  // rampe fra en lasteluke ned til bakken (PAG-1756, vestgavlen på Tøihuset, Vegars foto 22.11): b.ramper = [{x, y (midt under luka, på veggen),
  // n (utover), b (bredde), z (lukas terskel over foten), lengde (ut fra veggen), farge}]. Plankedekke med tverrlister (tråkklister) på to
  // langsgående bjelker og stolper ned til bakken; enden ligger på terrenget. Alt i husets egne nett (husark: farge som attributt, ingen nye tegnekall).
  if(b.ramper && !dim) b.ramper.forEach(R=>{
    const [nx,ny]=R.n, ex=ny, ey=-nx, L=R.lengde, z0=R.z+fasOff(R.x,R.y), x1=R.x+nx*L, y1=R.y+ny*L, z1=bakke(x1,y1)-fot+0.05;
    const fall=z0-z1, lang=Math.hypot(L,fall), helling=Math.atan2(fall,L), md=mat(R.farge,dim,null,{ds:true}), mm=mat(R.farge.map(c=>Math.round(c*0.86)),dim);
    const ry=Math.atan2(nx,-ny);   // lokal z langs n (som trappa)
    const plate=(w,t,l,cx,cy,cz,tilt)=>{ const g=new THREE.BoxGeometry(w,t,l); const m=new THREE.Mesh(g,md===null?mm:md); m.position.set(cx,cy,-cz); m.rotation.order='YXZ'; m.rotation.y=ry; m.rotation.x=tilt; m.castShadow=m.receiveShadow=true; return m; };
    const midt=(d,o=0)=>[R.x+nx*d+ex*o, z0-fall*d/L, R.y+ny*d+ey*o];
    // toner 1 (PAG-1789, rampe fra arkets tillegg på et hus som ikke er godkjent): der er hver farge et eget nett i byen, så rampa tegnes med to
    // stoffer (planker og lister i én tone, underlag og bjelker i den mørke) i stedet for ti
    const en=R.toner===1, mPl=en?mat(R.farge,dim):null;
    { const [cx,cy,cz]=midt(L/2); const m=plate(R.b,0.05,lang,cx,cy-0.01,cz,helling); m.material=en?mm:mat(R.farge.map(c=>Math.round(c*0.62)),dim); legg(m); }   // underlaget: mørkt i fugene mellom plankene
    // dekket: langsgående planker (14 cm, 1,5 cm fuge) i lys, grå-brun forvitret tre, hver planke litt ulik i tonen (Fable mottak 2, 22.11 17:10: foto 3)
    { const pb=0.14, fu=0.015, np=Math.max(3,Math.floor((R.b+fu)/(pb+fu))), w0=(R.b-(np-1)*fu)/np;
      for(let k=0;k<np;k++){ const o=-R.b/2+w0/2+k*(w0+fu), v=1+0.07*Math.sin(k*2.7+R.x), [cx,cy,cz]=midt(L/2,o);
        const m=plate(w0,0.03,lang,cx,cy+0.025,cz,helling); m.material=en?mPl:mat(R.farge.map(c=>Math.min(255,Math.round(c*v))),dim); legg(m); } }
    // tverrlistene: 3,5 cm høye og 4 cm brede, bare på den øvre delen av rampa og ikke kant i kant (som i fotoet); litt mørkere enn plankene, uten kastskygge
    for(let d=0.35; d<L*0.55; d+=0.42){ const [cx,cy,cz]=midt(d); const m=plate(R.b-0.6,0.035,0.04,cx,cy+0.057,cz,helling); m.material=en?mPl:mat(R.farge.map(c=>Math.round(c*0.92)),dim); m.castShadow=false; legg(m); }
    [-1,1].forEach(sd=>{ const o=sd*(R.b/2-0.12), [cx,cy,cz]=midt(L/2,o); const m=plate(0.12,0.22,lang,cx,cy-0.13,cz,helling); m.material=mm; legg(m);   // bjelkene
      [0.3,0.62].forEach(t=>{ const d=L*t, [px,py,pz]=midt(d,o), g0=bakke(R.x+nx*d+ex*o,R.y+ny*d+ey*o)-fot, hh=py-0.2-g0; if(hh<0.15) return;
        const g=new THREE.BoxGeometry(0.14,hh+0.3,0.14), st=new THREE.Mesh(g,mm); st.position.set(px,g0-0.3+(hh+0.3)/2,-pz); st.castShadow=true; legg(st); }); });
  });
  // balkong/veranda (additiv, gated på b.balkong — ingen kjede-steg skriver feltet): dekke + rekkverk, midt foran nede.
  // Vegar 10.11: «balkong/veranda midt foran, nede». Villa-scoped (bare bnr-13415889 har feltet).
  if(b.balkong && !dim){
    const {x,y,z,nx,ny,bredde,dyp}=b.balkong; const ang=Math.atan2(ny,nx);
    const g=new THREE.Group(); g.position.set(x,z,-y); g.rotation.y=ang;
    const mv=mat(wall,dim,b.veggs), mr=mat([236,232,224],dim);     // dekke i veggfarge, hvitt rekkverk
    const dekke=new THREE.Mesh(new THREE.BoxGeometry(dyp,0.18,bredde), mv); dekke.position.set(dyp/2,-0.09,0); dekke.castShadow=dekke.receiveShadow=true; g.add(dekke);
    const RH=1.0, rt=0.07;
    const front=new THREE.Mesh(new THREE.BoxGeometry(rt,RH,bredde), mr); front.position.set(dyp,RH/2,0); front.castShadow=true; g.add(front);
    [-1,1].forEach(s=>{ const side=new THREE.Mesh(new THREE.BoxGeometry(dyp,RH,rt), mr); side.position.set(dyp/2,RH/2,s*bredde/2); side.castShadow=true; g.add(side); });
    legg(g);
  }
  // Isegran sirkelfort (Vegar 10.11, rettet 12.11 mot dronebildet): ringmur av grå naturstein, flat kappe, én SMAL åpning mot land
  // med rette, parallelle murvanger, og en liten hvelvet inngang med buet torvtak bakerst. Erstatter et feiltegnet «hus».
  // b.fort = {cx, cy, ro (ytre radius), ri (indre), h, aapning (grader, åpningens retning mot land), aapning_m (åpningsbredde i meter,
  //           parallelle vanger), elveside (grader, gangbanens/bjelkenes side mot elva — avledet av vannet, ikke av åpningen)}
  if(b.fort && !dim){
    const F=b.fort, N=120, H=F.h||4.5, ro=F.ro, ri=F.ri, cx=F.cx, cy=F.cy, rmid=(ro+ri)/2;
    const g0=THREE.MathUtils.degToRad(F.aapning!=null?F.aapning:214);   // åpningens retning (mot grusstien fra land, SW)
    const Wd=F.aapning_m!=null?F.aapning_m:3.4;                          // åpningsbredde i meter (grusstiens bredde)
    const elv=THREE.MathUtils.degToRad(F.elveside!=null?F.elveside:335); // gangbanens side (mot elva, SE — avledet av data/vann.json)
    const P=(r,a,z)=>[cx+r*Math.cos(a), z, -(cy+r*Math.sin(a))];
    // åpningen er et parallelt gjennombrudd: muren fjernes der mid-radius-punktet ligger innenfor ±Wd/2 vinkelrett på åpningsretningen, på åpningssida
    const iGap=a=>{ const da=a-g0; return Math.cos(da)>0 && Math.abs(rmid*Math.sin(da))<Wd/2; };
    const pos=[], capPos=[], ZB=-1.8;   // murfoten går under terrenget: bakken inne ligger opptil 1,2 m under fotpunktet (ellers glipe med vann bak, PAG-1650)
    for(let i=0;i<N;i++){
      const a0=i*2*Math.PI/N, a1=(i+1)*2*Math.PI/N; if(iGap((a0+a1)/2)) continue;
      const Oo0=P(ro,a0,ZB),Oo1=P(ro,a1,ZB),Ot0=P(ro,a0,H),Ot1=P(ro,a1,H);
      const Io0=P(ri,a0,ZB),Io1=P(ri,a1,ZB),It0=P(ri,a0,H),It1=P(ri,a1,H);
      pos.push(...Oo0,...Oo1,...Ot1, ...Oo0,...Ot1,...Ot0);     // ytre flate
      pos.push(...Io1,...Io0,...It0, ...Io1,...It0,...It1);     // indre flate
      capPos.push(...Ot0,...Ot1,...It1, ...Ot0,...It1,...It0);  // kappa -> egen jevn flate (pkt 5)
    }
    [1,-1].forEach(s=>{                                          // to rette, parallelle murvanger kuttet vinkelrett på stien
      const ain=g0+s*Math.asin(Math.min(1,Wd/(2*ri))), aout=g0+s*Math.asin(Math.min(1,Wd/(2*ro)));
      const Io=P(ri,ain,ZB),Oo=P(ro,aout,ZB),It=P(ri,ain,H),Ot=P(ro,aout,H);
      const face=(s>0?[Io,Oo,Ot, Io,Ot,It]:[Oo,Io,It, Oo,It,Ot]);
      pos.push(...face.flat());
    });
    const fg=new THREE.BufferGeometry(); fg.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); fg.computeVertexNormals();
    const fm=new THREE.Mesh(fg, mat([146,145,139],dim,[98,97,93],{stein:true})); fm.castShadow=fm.receiveShadow=true; legg(fm);   // grå granitt, begge flater (Fable v8 pkt 3)
    // kappa som EGEN, jevn flate uten steinmønster (Fable v7 pkt 5: stein-teksturen laget trappetrinn på toppkanten; kappen skal være jevn hele veien rundt)
    const cg=new THREE.BufferGeometry(); cg.setAttribute('position',new THREE.Float32BufferAttribute(capPos,3)); cg.computeVertexNormals();
    const cm=new THREE.Mesh(cg, mat([172,170,163],dim)); cm.castShadow=true; cm.receiveShadow=true; legg(cm);   // grå kappe
    // PAG-1650 (Studio, 17.11) — tegnet om mot park-anlegg.no 05.2025 (Isegran1B dronefoto, Isegran2B/3B/13B/14B bakkefoto):
    //  * bakerst: plenen stiger som en voll opp mot bakmuren; den lave teglbuen med natursteinsvanger står i vollens fot
    //  * rund GRUSplass midt i med lav fundamentruin; grusstripe inn fra åpningen (aldri brostein på Isegran)
    //  * stålanlegget til høyre for åpningen (sett utenfra), mot elva: rustbrune bøyler (omvendt U) står mot innerflaten og går
    //    OVER kappa og litt ned på utsida (de brune «konsollene» i 1B), en trapp langs innerflaten fra plenen, og et grått
    //    ståldekk innenfor muren 0,5 m under kappa, båret av skrå rustbrune stag mot muren (3B), med netting-rekkverk på innerkanten
    const RAD=THREE.MathUtils.degToRad, sgn=(((elv-g0)%(2*Math.PI)+2*Math.PI)%(2*Math.PI))<Math.PI?1:-1;   // fra åpningen mot elvesida
    const gapA=Math.asin(Math.min(1,Wd/(2*ri)));
    const bit=(geo,m,x,y,z,ry)=>{ const o=new THREE.Mesh(geo,m); o.position.set(x,y,z); if(ry) o.rotation.y=ry; o.castShadow=o.receiveShadow=true; legg(o); return o; };
    const _z=new THREE.Vector3(0,0,1);
    const stag=(A,B,w,h,m)=>{ const a=new THREE.Vector3(...A), b2=new THREE.Vector3(...B), d=b2.clone().sub(a), L=d.length(); if(L<0.01) return;   // rett stykke fra A til B (three-koord.)
      const o=new THREE.Mesh(new THREE.BoxGeometry(w,h,L),m); o.position.copy(a).addScaledVector(d,0.5); o.quaternion.setFromUnitVectors(_z,d.normalize()); o.castShadow=true; legg(o); };
    const sektor=(r0,r1,a0,a1,hf,m,nr=1,na=24)=>{ const pv=[]; const V=(r,a)=>P(r,a,hf(r,a));   // ringsektor-flate med høyde hf(r,a), normal opp
      for(let i=0;i<nr;i++) for(let j=0;j<na;j++){ const ra=r0+(r1-r0)*i/nr, rb=r0+(r1-r0)*(i+1)/nr, aa=a0+(a1-a0)*j/na, ab=a0+(a1-a0)*(j+1)/na;
        let q=[V(ra,aa),V(rb,aa),V(rb,ab),V(ra,aa),V(rb,ab),V(ra,ab)]; if((a1-a0)<0) q=[q[0],q[2],q[1],q[3],q[5],q[4]]; q.forEach(v=>pv.push(...v)); }
      const gg=new THREE.BufferGeometry(); gg.setAttribute('position',new THREE.Float32BufferAttribute(pv,3)); gg.computeVertexNormals(); const o=new THREE.Mesh(gg,m); o.receiveShadow=true; legg(o); };
    // bakken inne i fortet ligger opptil 1,2 m under fotpunktet (gateFot); plenflata (gr-43) ligger 0,28 over bakken -> alt på bakken følger terrenget
    const gzr=(x,y)=>BK?bakke(x,y)-fot:0, PL=0.45;   // PL: over plenflata (hTer+0,03+0,28) med margin for dybdeforskyvningen
    const mgress=mat([128,180,136],dim,[92,142,108]), mstein=mat([146,145,139],dim,[98,97,93],{stein:true});
    // --- bakre voll + teglbue
    { const gb=g0+Math.PI, A=RAD(52), r0=ri-4.6, r1=ri-0.05, HV=2.45;   // vollen reiser seg rett bak buefronten (plassen går helt inntil buen, 1B)
      const ss=t=>{ t=Math.min(1,Math.max(0,t)); return t*t*(3-2*t); };
      sektor(r0,r1,gb-A,gb+A,(r,a)=>gzr(cx+r*Math.cos(a),cy+r*Math.sin(a))+0.03+HV*ss((r-r0)/1.9)*ss((A-Math.abs(a-gb))/RAD(22)),plenMat,12,48);   // samme plen som gårdsplassen: ingen kant
      const dd=ri-3.0, dx=cx+dd*Math.cos(gb), dy=cy+dd*Math.sin(gb);
      const gv=new THREE.Group(); gv.position.set(dx,gzr(dx,dy)-0.05,-dy); gv.rotation.y=g0;   // lokal +x peker ut av buen, mot plassen og åpningen
      const mtegl=mat([150,74,58],dim), mmork=mat([20,16,15],false);
      // fronten mot plassen (1B): lav natursteinsfront, mørk buet åpning med teglring; vollen ligger over og bak (ikke en rød «kuppel»)
      const front=new THREE.Mesh(new THREE.BoxGeometry(0.7,2.2,5.6), mstein); front.position.set(1.0,1.1,0); front.castShadow=front.receiveShadow=true; gv.add(front);
      const bueForm=(rB,hS,w)=>{ const s=new THREE.Shape(); s.moveTo(-w,0); s.lineTo(-w,hS); s.absarc(0,hS,rB,Math.PI,0,true); s.lineTo(w,0); s.lineTo(-w,0); return s; };
      const ring=bueForm(1.45,0.6,1.45); ring.holes.push(new THREE.Path(bueForm(1.12,0.6,1.12).getPoints(24)));   // ca. 2,2 m bred, 1,7 m høy åpning (1B)
      const rg=new THREE.Mesh(new THREE.ExtrudeGeometry(ring,{depth:0.14,bevelEnabled:false,curveSegments:24}), mtegl); rg.rotation.y=Math.PI/2; rg.position.set(1.36,0,0); rg.castShadow=true; gv.add(rg);   // teglbuen
      const hl=new THREE.Mesh(new THREE.ShapeGeometry(bueForm(1.12,0.6,1.12),24), mmork); hl.rotation.y=Math.PI/2; hl.position.set(1.37,0.001,0); gv.add(hl);   // mørkt hvelv
      [1,-1].forEach(s=>{
        const vm=new THREE.Mesh(new THREE.BoxGeometry(0.55,0.7,3.2), mstein); vm.position.set(0.7,0.35,s*4.2); vm.rotation.y=s*0.35; vm.castShadow=true; gv.add(vm); });   // lave murer ut i vollens fot
      legg(gv);
    }
    // --- rund grusplass + fundamentruin + grusstripe fra åpningen
    { const C=Math.cos(g0), S=Math.sin(g0), pt=t=>[cx+t*C, cy+t*S];   // t>0 mot åpningen, t<0 mot buen
      // grusflatene legges i bakkelaget (src/17, som de målte grusflatene): de følger terrenget og ligger over plenflata (gr-43)
      const [fx,fy]=pt(-5.5), hw=(Wd-0.3)/2, nx2=-S, ny2=C;
      F.grus=[ Array.from({length:40},(_,k)=>[fx+4.5*Math.cos(k*Math.PI/20), fy+4.5*Math.sin(k*Math.PI/20)]),   // plassen ligger rett foran buen (1B)
               [[...pt(-1.0)].map((v,k)=>v+(k?ny2:nx2)*hw), [...pt(ro+1.6)].map((v,k)=>v+(k?ny2:nx2)*hw), [...pt(ro+1.6)].map((v,k)=>v-(k?ny2:nx2)*hw), [...pt(-1.0)].map((v,k)=>v-(k?ny2:nx2)*hw)] ];
      const lx=Math.cos(g0-Math.PI/2), ly=Math.sin(g0-Math.PI/2), [bx0,by0]=pt(-5.2);
      const fg2=new THREE.Group(); fg2.position.set(bx0+0.8*lx,gzr(bx0+0.8*lx,by0+0.8*ly)+PL-0.05,-(by0+0.8*ly)); fg2.rotation.y=g0; const RW=2.6, RD=1.8, tk=0.35, hh=0.45;
      [[0,RD/2],[0,-RD/2]].forEach(([ox,oz])=>{ const w=new THREE.Mesh(new THREE.BoxGeometry(RW,hh,tk), mstein); w.position.set(ox,hh/2,oz); w.castShadow=true; fg2.add(w); });
      [[RW/2,0],[-RW/2,0]].forEach(([ox,oz])=>{ const w=new THREE.Mesh(new THREE.BoxGeometry(tk,hh,RD), mstein); w.position.set(ox,hh/2,oz); w.castShadow=true; fg2.add(w); });
      legg(fg2);
    }
    // --- stålanlegget: trapp -> dekk, med bøyler over kappa
    { const mcor=mat([98,58,36],dim), mst=mat([62,64,66],dim), mdk=mat([150,152,150],dim), mnett=mat([132,134,132],dim);
      const zd=H-0.5, ns=Math.round(zd/0.19), rise=zd/ns, run=0.27, rc=ri-0.75, BW=1.0, kL=Math.ceil(ns/2), land=1.0;
      const aS0=g0+sgn*(gapA+RAD(19));                        // trappas fot: ca. 5 m innenfor åpningens vange, til høyre utenfra (første bøyle i 1B)
      const aT=k=>aS0+sgn*(k*run+(k>kL?land:0))/rc;            // vinkel til trinn k (k=0 = bakken)
      const zT=k=>k*rise;
      const aD0=aT(ns)-sgn*0.5*run/rc, aD1=aD0+sgn*RAD(52);    // dekket: fra trappas topp og ~12 m mot elva (anlegget dekker ca. 80° av ringen i 1B)
      const rIn=ri-1.6;                                        // dekkets innerkant
      // gruskant langs muren under trapp og dekk (3B)
      { const b0=aS0-sgn*RAD(2), b1=aD1+sgn*RAD(1), n=30, ring=[];
        for(let k=0;k<=n;k++){ const a=b0+(b1-b0)*k/n; ring.push([cx+(ri-0.02)*Math.cos(a), cy+(ri-0.02)*Math.sin(a)]); }
        for(let k=n;k>=0;k--){ const a=b0+(b1-b0)*k/n; ring.push([cx+(ri-2.1)*Math.cos(a), cy+(ri-2.1)*Math.sin(a)]); }
        (F.grus=F.grus||[]).push(ring); }
      // trinn (gitterrister) + repos
      for(let k=1;k<=ns;k++){ const a=aT(k), z=zT(k); bit(new THREE.BoxGeometry(BW,0.05,run+0.03), mdk, cx+rc*Math.cos(a), z, -(cy+rc*Math.sin(a)), a);
        if(k===kL){ const al=a+sgn*(land/2+run/2)/rc; bit(new THREE.BoxGeometry(BW,0.06,land+0.02), mdk, cx+rc*Math.cos(al), z, -(cy+rc*Math.sin(al)), al); } }
      // vanger (begge sider) og håndløper + knelist på plensida, stykke for stykke langs buen
      const kant=(r,k,dz)=>{ const a=aT(k), a2=(k===kL)?aT(k)+sgn*land/rc:a; return [P(r,a,zT(k)+dz), P(r,a2,zT(k)+dz)]; };
      for(let k=0;k<ns;k++){
        [rc-BW/2-0.03, rc+BW/2+0.03].forEach(r=>{ const [,A]=kant(r,k,-0.12), [B]=kant(r,k+1,-0.12); stag(A,B,0.05,0.22,mst); if(k===kL){ const [a1,a2]=kant(r,k,-0.12); stag(a1,a2,0.05,0.22,mst); } });
        const r=rc-BW/2-0.05; [1.0,0.5].forEach(dz=>{ const [,A]=kant(r,k,dz), [B]=kant(r,k+1,dz); stag(A,B,0.05,0.05,mst); if(k===kL){ const [a1,a2]=kant(r,k,dz); stag(a1,a2,0.05,0.05,mst); } });
        if(k%3===0 || k===kL){ const [Q]=kant(r,k,0); stag([Q[0],Q[1]-0.12,Q[2]],[Q[0],Q[1]+1.0,Q[2]],0.06,0.06,mst); }
        if(k===kL){ const [Q]=kant(rc,k,0); stag([Q[0],gzr(Q[0],-Q[2])-0.1,Q[2]],[Q[0],Q[1]-0.1,Q[2]],0.1,0.1,mst); const [,Q2]=kant(rc,k,0); stag([Q2[0],gzr(Q2[0],-Q2[2])-0.1,Q2[2]],[Q2[0],Q2[1]-0.1,Q2[2]],0.1,0.1,mst); }   // reposet står på to stolper
      }
      // dekket: segmenter langs buen, kantbjelke under innerkanten
      const nd=Math.max(8,Math.round(Math.abs(aD1-aD0)*(ri-0.8)/0.7));
      for(let k=0;k<nd;k++){ const am=aD0+(aD1-aD0)*(k+0.5)/nd, rm=(ri-0.02+rIn)/2, len=Math.abs(aD1-aD0)/nd*ri+0.03;
        bit(new THREE.BoxGeometry(ri-0.02-rIn,0.1,len), mdk, cx+rm*Math.cos(am), zd-0.05, -(cy+rm*Math.sin(am)), am);
        const a0=aD0+(aD1-aD0)*k/nd, a1=aD0+(aD1-aD0)*(k+1)/nd;
        stag(P(rIn+0.05,a0,zd-0.22),P(rIn+0.05,a1,zd-0.22),0.08,0.22,mst);
        [1.08,0.55].forEach(dz=>stag(P(rIn+0.03,a0,zd+dz),P(rIn+0.03,a1,zd+dz),0.05,0.05,mst));
        [0.25,0.8].forEach(dz=>stag(P(rIn+0.03,a0,zd+dz),P(rIn+0.03,a1,zd+dz),0.025,0.025,mnett)); }   // nettingen leses åpen (3B): tynne tråder, ikke tette plater
      // rekkverk på dekkets ende mot elva (lukker dekket)
      stag(P(rIn,aD1,zd+1.08),P(ri-0.05,aD1,zd+1.08),0.05,0.05,mst);
      [0.55,0.25,0.8].forEach(dz=>stag(P(rIn,aD1,zd+dz),P(ri-0.05,aD1,zd+dz),0.025,0.025,mnett));
      // bøylene: én ca. hver 1,5 m fra trappas fot til dekkets ende. Stolpe mot innerflaten fra bakken, over kappa, ned på utsida
      const nH=Math.max(4,Math.round(Math.abs(aD1-aS0)*rmid/1.5));
      for(let j=0;j<=nH;j++){ const a=aS0+sgn*RAD(1.5)+(aD1-aS0-sgn*RAD(1.5))*j/nH, ip=ri-0.07, op=ro+0.06, zt=H+0.45;   // bøylen står ca. en halv meter over kappa (1B/3B)
        stag(P(ip-0.06,a,zt),P(op+0.06,a,zt),0.1,0.12,mcor);                  // over kappa
        stag(P(op,a,zt+0.06),P(op,a,H-0.55),0.1,0.1,mcor);                    // ned på utsida
        const ad=(a-aD0)*sgn, inD=ad>=-1e-6 && (aD1-a)*sgn>=-1e-6;
        // stolpe mot innerflaten: langs trappa fra bakken (3B); under dekket starter den ved stagets fot, ingen stolpeskog ned i plenen
        stag(P(ip,a,inD?zd-1.6:Math.min(0,gzr(cx+ip*Math.cos(a),cy+ip*Math.sin(a)))-0.1),P(ip,a,zt+0.06),0.12,0.1,mcor);
        if(inD){ stag(P(ip,a,zd-1.55),P(rIn+0.12,a,zd-0.15),0.1,0.1,mcor);   // skrått stag under dekket (3B)
                 stag(P(ip,a,zd-0.15),P(rIn+0.05,a,zd-0.15),0.12,0.12,mcor);  // dekkbjelke
                 stag(P(rIn+0.03,a,zd-0.1),P(rIn+0.03,a,zd+1.12),0.06,0.06,mst); }   // rekkverksstolpe
      }
    }
  }
  // veggfelt: del av en vegg i egen farge (to fasader under ett omriss i kommunekartet, f.eks. teglgård + pussgård)
  if(b.veggfelt && !dim){
    b.veggfelt.forEach(([x1,y1,x2,y2,r,g,bb,z0,z1,oo])=>{ if(FG && z0!=null){ const o=fasOff((x1+x2)/2,(y1+y2)/2); z0+=o; if(z1!=null) z1+=o; }   // fot per fasade (PAG-1778)
      const L=Math.hypot(x2-x1,y2-y1); if(L<0.3) return; let nx=(y2-y1)/L, ny=-(x2-x1)/L;
      if(iPoly([(x1+x2)/2+nx*0.2,(y1+y2)/2+ny*0.2],pts)){ nx=-nx; ny=-ny; }
      const o=oo!=null?oo:0.03, A=[x1+nx*o,y1+ny*o], B=[x2+nx*o,y2+ny*o];   // husarkets pussede felt står 4 cm ut, foran sokkelen (3 cm) og bak vinduene (5 cm), PAG-1756   // bånd/felt (f.eks. vannbord): valgfritt z-spenn [z0,z1], ellers hele veggen 0..h
      const za=(z0!==undefined&&z0!==null)?z0:0, zb=(z1!==undefined&&z1!==null)?z1:h;
      const gg=new THREE.BufferGeometry(); gg.setAttribute('position',new THREE.Float32BufferAttribute([A[0],za,-A[1], B[0],za,-B[1], B[0],zb,-B[1],  A[0],za,-A[1], B[0],zb,-B[1], A[0],zb,-A[1]],3));
      gg.computeVertexNormals(); legg(new THREE.Mesh(gg,mat([r,g,bb],dim,null,{ds:true})));
    });
  }
  // fasadesegmenter : én kropp etter DOM/Matrikkelen, men tegningen viser flere fasader på veggen. Hvert segment er en
  // veggflate i egen farge (fra_m–til_m langs veggen a→b); brannmurlinjen mellom to segmenter er en tynn mørk loddrett kant
  if(b.fasadesegmenter && !dim){
    const flate=(A,B,c)=>{ const gg=new THREE.BufferGeometry(); gg.setAttribute('position',new THREE.Float32BufferAttribute([A[0],0,-A[1], B[0],0,-B[1], B[0],h,-B[1],  A[0],0,-A[1], B[0],h,-B[1], A[0],h,-A[1]],3));
      gg.computeVertexNormals(); legg(new THREE.Mesh(gg,mat(c,dim,null,{ds:true}))); };
    b.fasadesegmenter.forEach(v=>{
      const [ax,ay]=v.a, [bx,by]=v.b, L=Math.hypot(bx-ax,by-ay); if(L<0.5) return;
      const ux=(bx-ax)/L, uy=(by-ay)/L;
      // omrissets kanter som ligger på segmentveggen (veggen a–b er rettet ut; omrisset kan ha små knekker langs den)
      const kanter=[];
      for(let k=0;k<pts.length;k++){ const p=pts[k], q=pts[(k+1)%pts.length], l=Math.hypot(q[0]-p[0],q[1]-p[1]); if(l<0.05) continue;
        if(Math.abs(((q[0]-p[0])*ux+(q[1]-p[1])*uy)/l)<0.97) continue;
        const d=pp=>Math.abs((pp[0]-ax)*uy-(pp[1]-ay)*ux); if(d(p)>0.6||d(q)>0.6) continue;
        let nx=(q[1]-p[1])/l, ny=-(q[0]-p[0])/l; if(iPoly([(p[0]+q[0])/2+nx*0.1,(p[1]+q[1])/2+ny*0.1],pts)){ nx=-nx; ny=-ny; }
        const s0=(p[0]-ax)*ux+(p[1]-ay)*uy, s1=(q[0]-ax)*ux+(q[1]-ay)*uy;
        kanter.push({p,q,s0,s1,nx,ny}); }
      const punkt=(K,s,o)=>{ const t=(s-K.s0)/(K.s1-K.s0); return [K.p[0]+(K.q[0]-K.p[0])*t+K.nx*o, K.p[1]+(K.q[1]-K.p[1])*t+K.ny*o]; };
      v.segmenter.forEach((sg,k)=>{
        kanter.forEach(K=>{ const lo=Math.max(sg.fra_m,Math.min(K.s0,K.s1)), hi=Math.min(sg.til_m,Math.max(K.s0,K.s1)); if(hi-lo<0.02) return;
          flate(punkt(K,lo,0.025),punkt(K,hi,0.025),sg.vegg); });
        if(k>0){ const c=v.segmenter[k-1].vegg, m=sg.fra_m;       // brannmurlinjen: 14 cm, mørk tone av de to fasadene
          const mork=[0,1,2].map(j=>Math.round(Math.min(c[j],sg.vegg[j])*0.42));
          const K=kanter.find(K=>m>=Math.min(K.s0,K.s1)-0.01 && m<=Math.max(K.s0,K.s1)+0.01);
          if(K){ const sn=Math.sign(K.s1-K.s0)||1; flate(punkt(K,m-0.07*sn,0.035),punkt(K,m+0.07*sn,0.035),mork); } }
      });
    });
  }
  if(b.arkader && !dim) b.arkader.forEach(A=>{ const g=bygArkade(A, pts, wall, dim, b.veggs); if(g) legg(g); });
  if(b.atrium && !dim){ const g=bygAtrium(b.atrium); if(g) legg(g); }
  // takvinduer: flate vinduer i takflaten (x, y, bredde, høyde langs fallet), som i kvartaltegningene 
  if(b.takvinduer && b.tak2 && !dim){ const S=b.th||0.82;
    b.takvinduer.forEach(([x,y,bw,bh])=>{
      const f=b.tak2.find(f=>iPoly([x,y],f)); if(!f) return;
      const W=f.slice(0,3).map(q=>new THREE.Vector3(q[0], h+q[2]*S, -q[1]));
      let nr=new THREE.Vector3().subVectors(W[1],W[0]).cross(new THREE.Vector3().subVectors(W[2],W[0])).normalize(); if(nr.y<0) nr.negate();
      if(nr.y>0.995) return;                                  // flatt tak: ingen takvindu
      const z=h+planZ(f,x,y)*S, P=new THREE.Vector3(x,z,-y);
      const oppF=new THREE.Vector3(0,1,0).sub(nr.clone().multiplyScalar(nr.y)).normalize(), tan=new THREE.Vector3().crossVectors(oppF,nr).normalize();
      [[bw+0.16,bh+0.16,0.03,[244,242,236]],[bw,bh,0.05,[52,58,68]]].forEach(([w2,h2,off,c])=>{
        const g=new THREE.PlaneGeometry(w2,h2); g.applyMatrix4(new THREE.Matrix4().makeBasis(tan,oppF,nr)); g.translate(P.x+nr.x*off,P.y+nr.y*off,P.z+nr.z*off);
        legg(new THREE.Mesh(g,mat(c,false))); });
    });
  }
  if(b.vind && b.vind.length && !dim){ const vind=FG ? b.vind.map(v=>{ const o=fasOff(v[0],v[1]); if(!o) return v; const w=v.slice(); w[2]=v[2]+o; return w; }) : b.vind;   // fot per fasade (PAG-1778)
    const vd=vindusData(vind, spesiell?-1:i, b, spesiell?0:fot); if(spesiell) grp.add(lagVinduer([vd])); else vinduSamling.push(vd); }
  // markiser over vinduer/fasader (bnr-193867987 / husark): skrå duk + forkappe + sidetrekanter
  if(b.markiser && !dim) b.markiser.forEach(M=>{
    const [nx,ny]=M.n, ex=ny, ey=-nx;
    const hb=(M.b||1.8)/2, ut=M.ut||0.9, fall=M.fall||0.8, kappeH=0.2;
    const zTop=M.z+fasOff(M.x,M.y), zBot=zTop-fall;
    const dukMat=mat(M.farge||[72,74,78],dim,null,{ds:true});
    const pt=(u,d,z)=>[M.x+ex*u+nx*d, z, -(M.y+ey*u+ny*d)];
    const addTri=(arr,p0,p1,p2)=>arr.push(...p0,...p1,...p2);
    const addQuad=(arr,p0,p1,p2,p3)=>{ addTri(arr,p0,p1,p2); addTri(arr,p0,p2,p3); };
    const pos=[];
    // skrå plate fra vegg (d=0, z=zTop) ut til forkant (d=ut, z=zBot)
    addQuad(pos, pt(-hb,0,zTop), pt(hb,0,zTop), pt(hb,ut,zBot), pt(-hb,ut,zBot));
    // liten rett kappe i forkant (fra zBot ned til zBot-kappeH)
    addQuad(pos, pt(-hb,ut,zBot), pt(hb,ut,zBot), pt(hb,ut,zBot-kappeH), pt(-hb,ut,zBot-kappeH));
    // sidetrekanter mellom vegg, forkant og skrå duk
    addTri(pos, pt(-hb,0,zTop), pt(-hb,ut,zBot), pt(-hb,0,zBot));
    addTri(pos, pt(hb,0,zTop), pt(hb,0,zBot), pt(hb,ut,zBot));
    const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3)); g.computeVertexNormals();
    const m=new THREE.Mesh(g,dukMat); m.castShadow=m.receiveShadow=true; legg(m);
  });
  // uteservering: små kafébord og stoler på bakken ved husets fot
  if(b.mobler && !dim) b.mobler.forEach(K=>{
    const [nx,ny]=K.n, ex=ny, ey=-nx;
    const ut=K.ut!=null?K.ut:1.0, antStoler=K.stoler!=null?K.stoler:2;
    const cx=K.x+nx*ut, cy=K.y+ny*ut;
    const bakkeZ=(BK?bakke(cx,cy):fot)-fot+fasOff(cx,cy);
    const mMobel=mat(K.farge||[128,132,134],dim);
    const bordH=0.72, plateT=0.04, bordB=0.6, bordD=0.6;
    const grpM=new THREE.Group();
    grpM.position.set(cx,bakkeZ,-cy);
    grpM.rotation.y=Math.atan2(nx,-ny);
    const boks=(sx,sy,sz,px,py,pz,ry=0)=>{ const o=new THREE.Mesh(new THREE.BoxGeometry(sx,sy,sz),mMobel); o.position.set(px,py,pz); if(ry) o.rotation.y=ry; o.castShadow=o.receiveShadow=true; grpM.add(o); };
    // bordplate og midtsøyle/fotkryss
    boks(bordB,plateT,bordD,0,bordH-plateT/2,0);
    boks(0.06,bordH-plateT,0.06,0,(bordH-plateT)/2,0);
    boks(0.36,0.03,0.05,0,0.015,0);
    boks(0.05,0.03,0.36,0,0.015,0);
    // stoler langs veggen på hver side av bordet (sete 0,45 m, rygg til 0,85 m)
    const seteH=0.45, ryggTopp=0.85, ryggH=ryggTopp-seteH, stolB=0.42, stolD=0.42;
    const sider=antStoler===1?[1]:[-1,1].slice(0,Math.min(2,antStoler));
    sider.forEach(side=>{
      const sx=side*(bordB/2+0.34);
      boks(stolB,0.04,stolD,sx,seteH,0);
      boks(0.04,ryggH,stolB,sx+side*(stolD/2-0.02),seteH+ryggH/2,0);
      [-1,1].forEach(lx=>[-1,1].forEach(lz=>{
        boks(0.035,seteH,0.035,sx+lx*(stolD/2-0.05),seteH/2,lz*(stolB/2-0.05));
      }));
    });
    legg(grpM);
  });
  grp.userData={i, b, h, spesiell, fot};
  if(spesiell){ grp.position.y=fot; flatGruppe(grp); city.add(grp); } else settFot(i, fot);
  buildings.push(grp);
});
// ---- nettene: ett per materiale, med byggindeks per punkt. Skyggekartet bruker husDybde, så løft og vekst følger med.
const husNett=[];
samler.forEach((biter, m)=>{
  const geo=mergeGeometries(biter, false); if(!geo) return;
  const mesh=new THREE.Mesh(geo, m); mesh.castShadow=mesh.receiveShadow=true; mesh.customDepthMaterial=husDybde; mesh.frustumCulled=false;
  city.add(mesh); husNett.push(mesh);
  let start=0; biter.forEach(bit=>{ const n=bit.getAttribute('position').count; if(!husDeler.has(bit.userData.bygg)) husDeler.set(bit.userData.bygg,[]); husDeler.get(bit.userData.bygg).push({mesh, start, antall:n}); start+=n; bit.dispose(); });
});
if(vinduSamling.length) city.add(lagVinduer(vinduSamling));
samler.clear();
// kontaktskygge rundt alle husføtter: ett nett for hele byen
{ const pos=[], alfa=[];
  DATA.bygg.forEach(b=>{ if(!b.p || b.p.length<3 || b.skjul || b.fort) return; const f=fotBaand(b.p, KONTAKT_BREDDE, BK ? (x,y)=>bakke(x,y)+KONTAKT_Y : KONTAKT_Y); pos.push(...f.pos); alfa.push(...f.alfa); });
  const g=new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos,3)); g.setAttribute('aAlfa', new THREE.Float32BufferAttribute(alfa,1));
  const m=new THREE.Mesh(g, kontaktMat); m.frustumCulled=false; m.renderOrder=1; city.add(m); }

export { husDeler };
