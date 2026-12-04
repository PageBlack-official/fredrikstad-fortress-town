import * as THREE from 'three';
import { DATA, scene } from './00_oppsett.js';
import { flatGruppe, mat } from './05_bygg.js';
import { hAt } from './08_festningsterrenget.js';
// ---- murer, plankegjerder og voller ----
const murer=new THREE.Group(); scene.add(murer);
function wallAlong(pts, hgt, thick, color, y0=0, opt=null){
  const m=opt&&opt.stein ? mat(color,false,opt.skygge||null,{stein:true}) : mat(color,false);   // stein: naturstein som Provianthusets sokkel (src/05)
  for(let k=0;k<pts.length-1;k++){
    const a=pts[k], c=pts[k+1]; const dx=c[0]-a[0], dy=c[1]-a[1]; const len=Math.hypot(dx,dy); if(len<0.3) continue;
    const g=new THREE.BoxGeometry(len+thick*0.5,hgt,thick); const w=new THREE.Mesh(g,m);
    w.position.set((a[0]+c[0])/2, y0+hAt((a[0]+c[0])/2,(a[1]+c[1])/2)+hgt/2, -(a[1]+c[1])/2); w.rotation.y=Math.atan2(dy,dx); w.castShadow=w.receiveShadow=true; murer.add(w);
  }
}
const I_FORT=(DATA.bygg||[]).filter(b=>b&&b.fort).map(b=>b.fort);   // sirkelfortet tegner sin egen ringmur (src/07)
(DATA.murer||[]).forEach(w=>{ if(w.p && w.p.every(q=>I_FORT.some(F=>Math.hypot(q[0]-F.cx,q[1]-F.cy)<(F.ro||16)+1.5))) return; if(w.t==='ruin') wallAlong(w.p, 3.6, 2.2, [196,188,174]); else wallAlong(w.p, w.t==='fence'?1.8:2.4, 0.6, w.t==='fence'?[206,192,170]:[214,206,192]); });
// gjerdelinjer som ligger i sporet til en teglmur (data/teglmurer.json), tegnes ikke: teglmuren erstatter dem (Kaserna)
const _iMur=(q)=>(DATA.teglmurer||[]).some(m=>{ const [a,c]=m.p, dx=c[0]-a[0], dy=c[1]-a[1], L2=dx*dx+dy*dy; const t=Math.max(0,Math.min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/L2)); return Math.hypot(q[0]-a[0]-t*dx,q[1]-a[1]-t*dy)<3; });
// gjerder, murer og hekker sett i ortofoto 2024 (data/gjerder.json, verktoy/bakke.py gjerder): {typ, p, h}; gammel form (bare punkter) = gjerde
(DATA.gjerder||[]).forEach(g=>{ const p=Array.isArray(g)?g:g.p, typ=Array.isArray(g)?'gjerde':g.typ, h=Array.isArray(g)?1.5:(g.h||1.2);
  if(!Array.isArray(g)&&g.skjul) return; if(p.every(_iMur)) return;
  const art=Array.isArray(g)?'':(g.art||'');   // art fra Street View: stakitt hvitt, plankegjerde/-port grått tre, smijern mørkt og tynt
  // beitegjerde/stolpegjerde (PAG-1789, beitet ved Krutthuset): brunt stakitt med toppsvill, og stolper med to bord, lest i Street View mai 2024
  const FG={stakitt:[236,234,226], plankegjerde:[150,136,120], plankeport:[150,136,120], smijern:[52,54,56], kjetting:[70,70,70], netting:[150,154,150], rekkverk:[200,200,196], beitegjerde:[124,94,70], stolpegjerde:[124,94,70]};   // samme farge: ett nett
  if(typ==='gjerde' && art==='stolpegjerde'){   // to bord på stolper hver 2. meter: man ser gjennom det, som i fotoet
    const c=FG.stolpegjerde; wallAlong(p, 0.1, 0.05, c, h*0.42); wallAlong(p, 0.1, 0.05, c, h-0.12);
    // stolpene: 0,32 m langs gjerdet (wallAlong tegner ikke stykker under 0,3 m)
    for(let k=0;k<p.length-1;k++){ const a=p[k], b=p[k+1], L=Math.hypot(b[0]-a[0],b[1]-a[1]), n=Math.max(1,Math.round(L/2));
      for(let i=(k?1:0);i<=n;i++){ const x=a[0]+(b[0]-a[0])*i/n, y=a[1]+(b[1]-a[1])*i/n, ux=(b[0]-a[0])/L*0.16, uy=(b[1]-a[1])/L*0.16; wallAlong([[x-ux,y-uy],[x+ux,y+uy]], h+0.05, 0.12, c); } }
    return; }
  if(typ==='hekk') wallAlong(p, h, g.b||0.9, g.farge||[104,146,96]); else if(typ==='mur'){ wallAlong(p, h, g.b||0.45, g.farge||[206,198,184], g.y0||0, g.stein?{stein:true, skygge:g.skygge}:null);
    // torv på muren (bastionsmuren på Isegran, PAG-1775): grønn kappe like bred som muren
    if(g.torv) wallAlong(p, g.torv.h||0.3, (g.b||0.45)+0.1, g.torv.farge||[118,150,92], (g.y0||0)+h); } else wallAlong(p, h, g.tykk||(art==='smijern'||art==='kjetting'?0.06:0.14), g.farge||FG[art]||[196,184,166]); });   // g.farge/g.tykk (Vegar 01.12, Torvgaten 59B): gjerde i husets farge, dør i gjerdet som eget felt
flatGruppe(murer);   // ett nett per murfarge
