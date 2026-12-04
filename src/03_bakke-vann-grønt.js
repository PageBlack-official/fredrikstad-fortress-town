import * as THREE from 'three';
import { U_SOL } from './02_lys.js';
import { registrer } from './tilstand.js';
import { DATA, Q0, TEX_VANN, scene, texLoader } from './00_oppsett.js';
// ---- bakke, vann, grønt ----
// BAKKEN (07.11, Vegar: «terreng/høyder fra vann til by»): data/bakke.json er Kartverkets DTM minus kartets bakkeplan (7,0 moh),
// verktoy/bakke_dtm.py. bakke(x,y) er høyden i modellkoordinater (bilineær, kantverdien utenfor rammen); VANN_Y er vannflaten.
// Uten bakke.json er alt som før: bakken i 0, vannet i 0,15.
const BK = DATA.bakke || null;
const VANN_Y = BK ? BK.vann : 0.15;
let BK_H = null;
if(BK){ const s=atob(BK.h); BK_H=new Float32Array(s.length); for(let i=0;i<s.length;i++) BK_H[i]=s.charCodeAt(i)*BK.s-BK.off; }
// portpassasjer (data/porter.json, typ hus): DTM under et porthus måler vollkrona (Voldporten: 3,1 m over veien midt under huset), så
// terrengnettet og gresset gikk gjennom tunnelen (Vegar 16.11: «Tunellen er gresslagt»). Punktene i passasjen (langs veien til 1 m
// utenfor endene, på tvers til 1,2 m utenfor buen) senkes til veien i porten. iPort(x,y) kan brukes av andre lag.
const PORTPASS=(BK?(DATA.porter||[]):[]).filter(pt=>pt&&pt.typ!=='mur'&&DATA.bygg&&DATA.bygg[pt.bygg]&&pt.ret).map(pt=>{
  const b=DATA.bygg[pt.bygg], L=Math.hypot(pt.ret[0],pt.ret[1])||1;
  return {cx:b.r[0], cy:b.r[1], ux:pt.ret[0]/L, uy:pt.ret[1]/L, a:pt.dyp/2+1, t:pt.pw/2+1.2, y:(pt.bunn!=null?pt.bunn:null)}; });
function iPort(x,y,ekstra=0){ return PORTPASS.some(p=>{ const dx=x-p.cx, dy=y-p.cy; return Math.abs(dx*p.ux+dy*p.uy)<=p.a+ekstra && Math.abs(-dx*p.uy+dy*p.ux)<=p.t+ekstra; }); }
if(BK) PORTPASS.forEach(p=>{ if(p.y==null) return; const r=Math.ceil((p.a+p.t)/BK.g)+1, ci=Math.round((p.cx-BK.x0)/BK.g), cj=Math.round((p.cy-BK.y0)/BK.g);
  for(let j=cj-r;j<=cj+r;j++) for(let i=ci-r;i<=ci+r;i++){ if(i<0||j<0||i>=BK.nx||j>=BK.ny) continue; const X=BK.x0+i*BK.g, Y=BK.y0+j*BK.g, dx=X-p.cx, dy=Y-p.cy;
    if(Math.abs(dx*p.ux+dy*p.uy)<=p.a && Math.abs(-dx*p.uy+dy*p.ux)<=p.t){ const k=j*BK.nx+i; BK_H[k]=Math.min(BK_H[k], p.y); } } });
function bakkeV(i,j){ i=Math.max(0,Math.min(BK.nx-1,i)); j=Math.max(0,Math.min(BK.ny-1,j)); return BK_H[j*BK.nx+i]; }
function bakke(x,y){ if(!BK) return 0; const fx=(x-BK.x0)/BK.g, fy=(y-BK.y0)/BK.g, i=Math.floor(fx), j=Math.floor(fy), tx=Math.min(1,Math.max(0,fx-i)), ty=Math.min(1,Math.max(0,fy-j));
  return (bakkeV(i,j)*(1-tx)+bakkeV(i+1,j)*tx)*(1-ty)+(bakkeV(i,j+1)*(1-tx)+bakkeV(i+1,j+1)*tx)*ty; }
// laveste bakke langs et omriss (husfot): kantene samples hver meter
function bakkeFot(pts){ if(!BK || !pts || !pts.length) return 0; let m=Infinity; for(let k=0;k<pts.length;k++){ const a=pts[k], c=pts[(k+1)%pts.length], n=Math.max(1,Math.ceil(Math.hypot(c[0]-a[0],c[1]-a[1])));
  for(let j=0;j<n;j++) m=Math.min(m, bakke(a[0]+(c[0]-a[0])*j/n, a[1]+(c[1]-a[1])*j/n)); } return m; }
const ground = new THREE.Mesh(new THREE.PlaneGeometry(6000,6000), new THREE.MeshBasicMaterial({color:0xefece4}));
ground.rotation.x=-Math.PI/2; ground.position.y=BK ? VANN_Y-0.4 : 0; ground.receiveShadow=true; scene.add(ground);

function polyShape(pts){
  const s = new THREE.Shape(pts.map(p=>new THREE.Vector2(p[0], p[1])));
  return s;
}
// BAKKELAG (avvik A8): flater som ligger nesten i samme høyde (brostein 5 cm, veier 7–10 cm, flater 9 cm, parkering 12 cm,
// gress 28 cm) z-kjempet på avstand og flimret når kartet ble flyttet («tagger»). Rekkefølgen avgjøres nå i dybdetesten med
// polygonOffset per lag, ikke av centimeterforskjeller: lag 0 terreng/brostein, 1 veier, 2 flater, 3 parkering, 4 gress.
const BAKKELAG={terreng:0, brostein:0, vei:1, flate:2, parkering:3, gress:4};
// Innen et lag får hver farge sitt underlag (0–3), så to veier eller to flater av ulik type som overlapper, heller ikke kjemper.
function bakkelag(mat, lag, under=0){ mat.polygonOffset=true; mat.polygonOffsetFactor=-lag; mat.polygonOffsetUnits=-4*lag-under; mat.userData.bakkelag=[lag,under]; return mat; }
// I BROSTEINSFLATEN (avvik A15): brostein er grunnen der (src/04). En brosteinsflate, et brosteinsbånd i en vei eller et
// parkeringsfelt i brostein oppå grunnen er samme stein et par centimeter høyere: streken (01) tegnet kanten som en skjøt over
// Torvet og langs gatene. Slike flater tegnes ikke; oppmerkingen står. iBrostein(x,y): punktet ligger i brosteinsflaten.
const _BR=(DATA.brostein&&DATA.brostein.length>2)?DATA.brostein:null;
function iBrostein(x,y){ if(!_BR) return false; let inne=false; for(let k=0,j=_BR.length-1;k<_BR.length;j=k++){ const a=_BR[k],c=_BR[j];
  if((a[1]>y)!==(c[1]>y) && x<(c[0]-a[0])*(y-a[1])/(c[1]-a[1]+1e-12)+a[0]) inne=!inne; } return inne; }
function alleIBrostein(pts){ return pts.every(q=>iBrostein(q[0],q[1])); }
function flat(pts, y, mat){
  if (pts.length<3) return null;
  const g = new THREE.ShapeGeometry(polyShape(pts));
  g.rotateX(-Math.PI/2); // (x,y)->(x,0,-y)
  const m = new THREE.Mesh(g, mat); m.position.y=y; m.receiveShadow=true; scene.add(m); return m;
}
// vann med levende overflate: malt blått som trykket, lysere grunt vann mot land, skumkant langs strendene og
// en tynn ring litt ute (som Townscaper), Vegars penselstrøk svakt over, og myke speilinger av hus og trær.
// Kanttypen kommer fra data (data/vann.json «kant», målt mot ortofoto 2024 i verktoy/vann.py, bakt inn i vannfeltets g-kanal):
// naturlig kant skyller inn med skum, kai og mur står rett og rolig
const VF = DATA.vannfelt || null;
const waterMat = new THREE.ShaderMaterial({
  uniforms:{t:{value:0}, strek:{value:null}, c1:{value:new THREE.Color('rgb(150,212,224)')}, c2:{value:new THREE.Color('rgb(112,186,206)')}, hi:{value:new THREE.Color(0xf4fbf8)},
    grunt:{value:new THREE.Color('rgb(190,230,230)')}, skum:{value:new THREE.Color('rgb(250,252,247)')}, fjern:{value:new THREE.Color('rgb(206,228,226)')},
    tFelt:{value:null}, felt:{value:new THREE.Vector4(0,0,1,1)}, maks:{value:VF?VF.maks:42}, harFelt:{value:VF?1:0},
    tRefl:{value:null}, reflPV:{value:new THREE.Matrix4()}, res:{value:new THREE.Vector2(2,2)}, reflStyrke:{value:0}, natt:U_SOL.natt, sentrum:{value:new THREE.Vector2(10,0)}, solD:{value:new THREE.Vector3(0.3,0.6,-0.7)}, gloett:{value:Q0.get('gloett')==='0'?0:1}, uKaiskum:{value:Q0.get('kaiskum')==='0'?0:1}, vindV:{value:new THREE.Vector2(0,0)}, vindF:{value:0}, fergeW:{value:[new THREE.Vector4(), new THREE.Vector4()]}, uKjol:{value:0}, uGull:{value:new THREE.Vector4(1,0.7,0.3,0)}, uSolV:{value:new THREE.Vector3(0,1,0)}, uHS:{value:0}, uHSol:{value:new THREE.Color(1,1,1)}, uHMot:{value:new THREE.Color(1,1,1)}, uHSen:{value:new THREE.Color(1,1,1)}},
  vertexShader:`varying vec3 wp; void main(){ vec4 w=modelMatrix*vec4(position,1.); wp=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader:`uniform float t, maks, harFelt, reflStyrke, gloett, uKaiskum, natt, vindF, uKjol; uniform vec2 vindV; uniform vec4 fergeW[2]; uniform vec3 solD; uniform sampler2D strek, tFelt, tRefl; uniform vec3 c1,c2,hi,grunt,skum,fjern; uniform vec4 felt; uniform vec2 res, sentrum; uniform mat4 reflPV; varying vec3 wp; uniform vec4 uGull; uniform vec3 uSolV, uHSol, uHMot, uHSen; uniform float uHS;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  // tynn linje i avstand r fra land, bredde w (meter), aldri tynnere enn én piksel (ingen flimring)
  float linje(float d, float r, float w, float pm){ float ww=max(w,pm*1.2); return (1.-smoothstep(ww*0.5, ww*0.5+pm, abs(d-r))) * min(1., w/ww+0.25); }
  void main(){ vec2 p=wp.xz*0.02;
    // vinden (SOT LIV 1 steg 2, 23_vaer fra MET): bølgemønsteret driver med vinden (vindV = retningen vinden blåser mot, i xz) og blir
    // litt tydeligere jo mer det blåser (vs). Uten vind (vindF 0: ukjent eller ?vind=0) er alt som før, tall for tall.
    float vs=clamp(vindF/12.,0.,1.);
    vec2 d1=vindF>0. ? -vindV*(0.035+0.006*min(vindF,15.)) : vec2(.05,.03);
    vec2 d2=vindF>0. ? -vindV*(0.05+0.009*min(vindF,15.)) : -vec2(.07,0.);
    vec2 d3=vindF>0. ? -vindV*(0.004+0.0008*min(vindF,15.)) : vec2(.006,.002);
    float a=n(p*1.3+d1*t); float b=n(p*3.1+d2*t);
    float pm=max(fwidth(wp.x),fwidth(wp.z));                       // meter per piksel her
    vec3 c=mix(c1,c2,a*(.8+.15*vs));
    float s1=texture2D(strek, wp.xz/vec2(140.,110.)+d3*t).a; float s2=texture2D(strek, wp.xz/vec2(220.,180.)*vec2(-1.,1.)+vec2(-t*.004,t*.003)+.37).a;
    float s=max(s1*smoothstep(.25,.75,b), s2*.7*smoothstep(.3,.8,a));
    float d=maks, kai=0.;
    // vannfeltet (verktoy/vann.py): r = avstand til land, g = 1 der nærmeste strandkant er kai, mur eller brygge
    if(harFelt>0.5){ vec4 fe=texture2D(tFelt, vec2((wp.x-felt.x)/felt.z, (-wp.z-felt.y)/felt.w)); d=fe.r*maks; kai=smoothstep(0.25,0.75,fe.g); }
    // grunt vann nær land: lysere og litt grønnere, med myk overgang; ved kaia er det dypt helt inn
    float grunn=(1.-smoothstep(0.,24.,d))*(1.-0.75*kai);
    c=mix(c, grunt, grunn*grunn*0.62);
    // speilinger av hus og trær (rendret speilvendt i et eget lag), med rolig krusning
    if(reflStyrke>0.){ vec4 q=reflPV*vec4(wp,1.); vec2 uv=q.xy/q.w*0.5+0.5;   /* speilet slås opp der vannpunktet lå da speilet ble tegnet (14): det følger byen mens kartet beveger seg */ vec2 kr=vec2(n(wp.xz*0.18+vec2(0.,t*0.35))-0.5, n(wp.xz*0.07-vec2(t*0.2,0.))-0.5)*vec2(0.004,0.010);
      vec4 r=texture2D(tRefl, uv+kr); float kant=smoothstep(0.,0.04,uv.x)*smoothstep(1.,0.96,uv.x)*smoothstep(0.,0.04,uv.y)*smoothstep(1.,0.96,uv.y); float rk=reflStyrke*r.a*kant*(0.75+0.25*b); c=mix(c, mix(c,r.rgb,0.55)*0.97, rk); }
    // penselstrøkene, svakere enn før og borte i skumkanten
    c=mix(c,hi,s*(.42+.16*vs)*(1.-grunn*0.7));
    // skumkant langs land: bølgete, pustende, minst ca. halvannen piksel bred så den holder i oversikten
    float wob=(n(wp.xz*0.32+vec2(t*0.11,-t*0.07))-0.5)*1.1+(n(wp.xz*1.4-vec2(t*0.17,0.))-0.5)*0.45;
    float bw=max(1.7, pm*2.0);
    float skumK=1.-smoothstep(bw*0.55, bw*0.55+max(pm,0.35), d+wob*0.55);
    // lys glorie like utenfor skummet
    float glor=(1.-smoothstep(0.,8.,d))*0.26;
    // tynn ring et stykke ute som puster sakte inn og ut
    float rr=4.6+0.9*sin(t*0.55+n(wp.xz*0.02)*6.28)+wob*0.9;
    float ring=linje(d, rr, 0.45, pm)*0.42*(1.-smoothstep(8.,12.,rr));
    // naturlig kant (gress, stein, siv): vannet skyller inn med skum, glorie og ringen som puster.
    // kai og mur: rett, rolig kant uten skum; en smal, mørk stripe der muren går ned i vannet og en svak lys refleks like utenfor
    float nat=1.-kai;
    // (Vegar: «savner livet i vannet, hvordan det skummer langs bryggene»): kai og brygge får også skum, smalere og svakere enn
    // stranda (vannet slår mot muren), og glorien like utenfor. Ringen som puster hører til naturlig kant. ?kaiskum=0 slår av.
    float slag=0.5+0.5*sin(t*(1.3+0.06*min(vindF,15.))+n(wp.xz*0.05)*6.28);   // slår fortere mot muren når det blåser                                   // bølgeslaget mot muren puster
    float kaiSkum=kai*uKaiskum*(1.-smoothstep(bw*0.5, bw*0.5+max(pm,0.35)+0.6*slag, d+wob*0.45));
    float kaiRing=kai*uKaiskum*linje(d, 2.2+1.4*slag+wob*0.6, 0.35, pm)*0.3;                // en svak ring som ruller ut fra muren
    c=mix(c, skum, max(max(skumK, ring), glor)*nat + max(max(kaiSkum*0.85, kaiRing), glor*0.6*kai));
    // kjølvann (SOT LIV 1 steg 5, liv.js): bak hver ferge i fart (fergeW = x, z, fart x, fart z) en Kelvin-kile (19,5°, tan 0,35) med en
    // urolig stripe i midten, som blekner over 70 m og med farten. Av (uKjol 0) hoppes alt over.
    if(uKjol>0.){ float kj=0.;
      for(int i=0;i<2;i++){ vec4 f=fergeW[i]; float sp=length(f.zw); if(sp<0.2) continue; vec2 dr=f.zw/sp; vec2 r=wp.xz-f.xy;
        float al=-dot(r,dr); if(al<0. || al>70.) continue; float ac=abs(dot(r,vec2(-dr.y,dr.x)));
        float wv=(n(wp.xz*0.25+vec2(t*0.3,0.))-0.5)*1.2;
        float kil=abs(ac-al*0.35-1.5+wv);
        float lk=1.-smoothstep(0.2, 0.7+al*0.015, kil);
        float midt=(1.-smoothstep(0.6, 2.2+al*0.03, ac))*(1.-smoothstep(5.,40.,al))*(0.6+0.4*n(wp.xz*0.6+vec2(t*0.8,0.)));
        float fade=(1.-smoothstep(25.,70.,al))*clamp(sp/2.5,0.,1.);
        kj=max(kj,(lk*0.55+midt*0.5)*fade); }
      c=mix(c, skum, kj*0.75*uKjol); }
    float kw=max(0.55, pm*1.3);
    float murK=(1.-smoothstep(kw*0.5, kw*0.5+max(pm,0.25), d))*kai;
    float refl=(1.-smoothstep(0.,3.5,d))*smoothstep(kw*0.5,kw*1.2,d)*kai*0.16;
    c=mix(c, hi, refl);
    c=mix(c, c*vec3(0.62,0.70,0.74), murK*0.85);
    // solgløtt (lys-og-bevegelse pkt. 3): sola speiler seg i små bølger, så glitteret glir når byen dreies.
    // Normalen kommer fra den samme bølgestøyen som fargen; smal topp (glitter) og en bred, svak glans rundt. Sparsomt, og borte ved kai og i skummet.
    if(gloett>0.){ vec2 q2=wp.xz*0.9+vec2(t*0.35,t*0.21); float e=0.35;
      float hx=n(q2+vec2(e,0.))-n(q2-vec2(e,0.)), hz=n(q2+vec2(0.,e))-n(q2-vec2(0.,e));
      vec3 nn=normalize(vec3(-hx*1.6,1.,-hz*1.6)); vec3 v=normalize(cameraPosition-wp); vec3 hh=normalize(normalize(solD)+v);
      float sp=max(dot(nn,hh),0.); float glitter=pow(sp,260.)*step(0.62,n(wp.xz*2.3+vec2(t*0.6,-t*0.4))); float glans=pow(sp,22.)*0.10;
      c=mix(c, vec3(1.,0.985,0.93), clamp((glitter*1.1+glans)*gloett*(1.-kai)*(1.-skumK),0.,0.9)); }
    // lav sol (SOT LIV 2 steg 4, solgang.js): himmelens farge speiles i vannet (uHS), og en gullstripe går mot sola på elva og vollgravene
    // (uGull: farge og styrke). Stripa er den samme glansen som gløttet over, men mot den lave sola, bredere bølger og et lengre spor.
    // Av (uHS 0, uGull.a 0) hoppes alt over.
    if(uHS>0.){ vec3 v0=normalize(cameraPosition-wp); vec2 hz=normalize(-v0.xz+vec2(1e-5)), sz=normalize(uSolV.xz+vec2(1e-5)); float cs=dot(hz,sz);
      float e=clamp(v0.y,0.,1.); vec3 hor=mix(uHMot, uHSol, smoothstep(-0.7,1.,cs)); vec3 him=mix(hor, uHSen, smoothstep(0.,0.8,e));
      c=mix(c, c*0.35+him*0.75, uHS*0.55*(1.-kai*0.5)); }
    // Stripa er tegnet, ikke speilglans (den krever et flatt blikk kartet aldri har): et bånd på vannet fra der kameraet står mot sola,
    // smalt nær og bredere langt ute, brutt opp i vannrette strøk som glitrer (bølgene). Ingen tegnekall: vannet er i livlaget alt.
    if(uGull.a>0.){ vec2 sz=normalize(uSolV.xz+vec2(1e-5)); vec2 r=wp.xz-cameraPosition.xz; float al=dot(r,sz);
      if(al>0.){ float ac=abs(r.x*sz.y-r.y*sz.x); float w=6.+al*0.16;
        float band=1.-smoothstep(w*0.35, w, ac+(n(wp.xz*0.05)-0.5)*w*0.5);
        vec2 sv=vec2(dot(wp.xz,sz), wp.x*sz.y-wp.z*sz.x);                 // langs sola / på tvers
        float strok=smoothstep(0.45,0.75, n(vec2(sv.x*0.55, sv.y*0.09)+vec2(t*0.35,0.)));   // korte vannrette strøk på tvers av stripa
        float gnist=step(0.82, n(wp.xz*1.3+vec2(t*0.6,-t*0.4)))*0.8;
        c=mix(c, uGull.rgb, clamp(band*(0.30+0.55*strok+gnist)*uGull.a*(1.-kai*0.6)*(1.-skumK),0.,0.9)); } }
    // langt ute: vannet blir lysere og roligere, så byen står i fokus
    float u=smoothstep(650.,1500.,length(wp.xz-vec2(sentrum.x,-sentrum.y)));
    c=mix(c, fjern, u*0.55);
    c=mix(c, c*vec3(0.10,0.14,0.30), natt);   // kveld (23_vaer)
    gl_FragColor=vec4(c,1.);
  #include <colorspace_fragment>
  }`
});
const vTex=texLoader.load(TEX_VANN); vTex.wrapS=vTex.wrapT=THREE.RepeatWrapping; waterMat.uniforms.strek.value=vTex;
if(VF){ const ft=texLoader.load(VF.png); ft.minFilter=THREE.LinearFilter; ft.magFilter=THREE.LinearFilter; ft.generateMipmaps=false; ft.colorSpace=THREE.NoColorSpace;
  waterMat.uniforms.tFelt.value=ft; waterMat.uniforms.felt.value.set(VF.x0,VF.y0,VF.w,VF.h); }
const waterLayer = [];
function flatH(pts, holes, y, mat){
  if (pts.length<3) return null;
  const sh=polyShape(pts); (holes||[]).forEach(hh=>{ if(hh.length>2) sh.holes.push(new THREE.Path(hh.map(p=>new THREE.Vector2(p[0],p[1])))); });
  const g=new THREE.ShapeGeometry(sh); g.rotateX(-Math.PI/2);
  const m=new THREE.Mesh(g,mat); m.position.y=y; m.receiveShadow=true; scene.add(m); return m;
}
DATA.vann.forEach(w=>{ const t=w.t; if (t.natural==='water'||t.water||['riverbank','dock','canal'].includes(t.waterway)) { const m=flatH(w.p,w.h,VANN_Y,waterMat); if(m) waterLayer.push(m);} });


// elva Glomma rundt byen: fallback-stripe hvis data mangler
registrer({ waterMat: () => waterMat });   // brukes av tidligere moduler via SENERE (tilstand.js)

export { BAKKELAG, BK, VANN_Y, alleIBrostein, iPort, bakke, bakkeFot, bakkelag, flat, flatH, polyShape, waterLayer, waterMat };
