// Tjenestearbeider: kartet virker uten nett etter første besøk. Versjonen i navnet byttes av bygg.py, så ny versjon rydder gammel buffer.
// (31.12.2026) To feil ga gammelt kart til den som hadde vært her før: navnet fulgte bare dataene (ren kodeendring nådde aldri ut), og addAll
// hentet gjennom nettleserens 10-minutters buffer og lagret den gamle siden under det nye navnet. Nå følger navnet både siden og dataene,
// siden hentes forbi alle buffere, dataadressen bærer sin egen sum, og siden selv tas fra nettet først (bufferen brukes uten nett eller etter 4 s).
const NAVN='gamlebyen-41-16b0657d';
const DATA='data/by.json?v=4353c87a';
const FILER=[DATA,
 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js',
 'https://cdn.jsdelivr.net/npm/maplibre-gl@6.14.0/dist/maplibre-gl.mjs','https://cdn.jsdelivr.net/npm/maplibre-gl@6.14.0/dist/maplibre-gl-shared.mjs','https://cdn.jsdelivr.net/npm/maplibre-gl@6.14.0/dist/maplibre-gl-worker.mjs',
 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/shaders/FXAAShader.js','https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/utils/BufferGeometryUtils.js'];   // three/addons-modulene koden importerer; bygg.py leser dem fra src (25.12.2026: BufferGeometryUtils.js manglet)
const FERSKE=['assets/vann.png','assets/pensel.png'];   // adresser uten sum: hentes alltid på nytt ved ny versjon
const ROT=new URL('./',self.location).pathname;
const hentSiden=async c=>{ const r=await fetch('./?v='+NAVN,{cache:'reload'}); if(!r.ok) throw new Error('siden: '+r.status); await c.put('index.html',r.clone()); await c.put('./',r); };
self.addEventListener('install',e=>{ e.waitUntil(caches.open(NAVN).then(c=>Promise.all([hentSiden(c),c.addAll(FILER),c.addAll(FERSKE.map(f=>new Request(f,{cache:'reload'})))])).then(()=>self.skipWaiting())); });
// Utgavene før 31.12.2026 kl. 02.43 viste siden fra bufferen, så første åpning etterpå ga gammelt kart. De kjennes på at dataene lå uten sum.
// Fant vi en slik, lastes fanen på nytt én gang, med samme adresse. Nyere utgaver tar siden fra nettet og røres ikke.
const foerRettingen=async ks=>{ for(const k of ks) if(k!==NAVN&&await (await caches.open(k)).match('data/by.json')) return true; return false; };
self.addEventListener('activate',e=>{ e.waitUntil((async()=>{
  const ks=await caches.keys(),gammel=await foerRettingen(ks).catch(()=>false);
  await Promise.all(ks.filter(k=>k!==NAVN).map(k=>caches.delete(k))); await self.clients.claim();
  if(gammel) for(const c of await self.clients.matchAll({type:'window'})){ const p=new URL(c.url).pathname; if((p===ROT||p===ROT+'index.html')&&c.navigate) c.navigate(c.url).catch(()=>{}); }
})()); });
async function siden(req){
  const nett=fetch(req.url,{cache:'no-cache',credentials:'same-origin'}).then(r=>{ if(!r.ok) throw new Error(r.status); return r; });
  nett.catch(()=>{});
  const lagret=await caches.match('./'); if(!lagret) return nett;
  return Promise.race([nett.catch(()=>lagret),new Promise(ok=>setTimeout(()=>ok(lagret),4000))]);
}
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET') return;
  const p=new URL(e.request.url);
  if(e.request.mode==='navigate'&&p.origin===self.location.origin&&(p.pathname===ROT||p.pathname===ROT+'index.html')){ e.respondWith(siden(e.request)); return; }
  e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)));
});
