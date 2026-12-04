Laget oppdrag/29-tekstur.py som oppdaterer datalag.py, src/00_oppsett.js, src/05_bygg.js og src/07_*.js bak bryteren ?tekstur=1 med idempotente, nøyaktige tekstbytter.
[VERIFISERT] 07-fila er ikke navngitt med fullt navn i oppgaven, men 07_vinduer-dører-og-porter.js matcher glob('src/07_*.js') i vedlegget.
[GJETTET] uPanel og uPuss er bare satt på m.userData uten ekstra flagg i m.userData.opt (som bare har ds, stein, tegl, forv), og aSkygge.b bruker + 2 for panel og + 4 for puss (+ 6 dersom begge mot formodning skulle inntreffe).
[GJETTET] I samleMesh er panel/puss lagt til SK.b på FARGE_ATTR-husarkhus, og uPanel/uPuss styrer ikke-FARGE_ATTR-vegger; for ikke-husarkhus i FARGE_ATTR-modus blir SK.b lik s.b uten flagg.Python# FIL: oppdrag/29-tekstur.py
import glob
import os
import sys


def assert_replace(text: str, old: str, new: str, count: int, label: str) -> str:
    found = text.count(old)
    assert found == count, f"{label}: forventet {count} treff for anker, fant {found}"
    return text.replace(old, new, count)


def update_file(path: str, marker: str, transform, label: str) -> tuple[str, int]:
    with open(path, "r", encoding="utf-8") as f:
        original = f.read()
    if marker in original:
        return "allerede rettet", 0
    updated, changes = transform(original)
    assert changes > 0, f"{label}: ingen bytter utført"
    with open(path, "w", encoding="utf-8") as f:
        f.write(updated)
    return "rettet", changes


def transform_datalag(src: str) -> tuple[str, int]:
    anchor = """    data = takakse.rett_alle(legg_paa_dom(data), hopp_over=set(husark_ark()) | set(dom_hus()))  # Vegars dom (Del A) står fryst
    data.pop('_takakse', None)
    return data"""
    replacement = """    data = takakse.rett_alle(legg_paa_dom(data), hopp_over=set(husark_ark()) | set(dom_hus()))  # Vegars dom (Del A) står fryst
    data.pop('_takakse', None)
    _vm_sti = os.path.join(os.path.abspath(os.path.join(ROT, '..', '..', 'gemini-ligner')), 'kilder', 'vegg-materiale.json')
    if os.path.exists(_vm_sti):
        _vm_hus = (json.load(open(_vm_sti, encoding='utf-8')) or {}).get('hus') or {}
        for _x in data.get('bygg') or []:
            if _x.get('vegg_tegl'):
                continue
            _bid = str(_x.get('id') or '')
            _mat = _vm_hus.get(_bid)
            if _mat is None and '~' in _bid:
                _mat = _vm_hus.get(_bid.split('~', 1)[0])
            if _mat == 'panel':
                _x['vegg_panel'] = 1
            elif _mat == 'puss':
                _x['vegg_puss'] = 1
            elif _mat == 'tegl':
                _x['vegg_tegl_lest'] = 1
    return data"""
    out = assert_replace(src, anchor, replacement, 1, "datalag.py")
    return out, 1


def transform_00(src: str) -> tuple[str, int]:
    anchor = "const Q0=new URLSearchParams(location.search);"
    replacement = "const Q0=new URLSearchParams(location.search);\nconst TEKSTUR = Q0.get('tekstur') === '1';"
    out = assert_replace(src, anchor, replacement, 1, "00_oppsett.js")
    return out, 1


def transform_05(src: str) -> tuple[str, int]:
    changes = 0
    out = src

    a1 = "import { INK, Q0, STIL, scene } from './00_oppsett.js';"
    r1 = "import { INK, Q0, STIL, TEKSTUR, scene } from './00_oppsett.js';"
    out = assert_replace(out, a1, r1, 1, "05 import")
    changes += 1

    a2 = """function mat(rgb, dim, sk, opt={}){
  const key = (opt.attr?'A':rgb.join(',')+(dim?'d':'')+(sk?'s'+sk.join(','):''))+(opt.ds?'D':'')+(opt.vindu?'V':'')+(opt.stein?'St':'')+(opt.tegl?'Tg':'')+(opt.forv?'Fv':'');"""
    r2 = """function mat(rgb, dim, sk, opt={}){
  const key = (opt.attr?'A':rgb.join(',')+(dim?'d':'')+(sk?'s'+sk.join(','):''))+(opt.ds?'D':'')+(opt.vindu?'V':'')+(opt.stein?'St':'')+(opt.tegl?'Tg':'')+(opt.forv?'Fv':'')+(TEKSTUR&&opt.panel?'Pn':'')+(TEKSTUR&&opt.puss?'Ps':'');"""
    out = assert_replace(out, a2, r2, 1, "05 mat key")
    changes += 1

    a3 = """      uniforms:Object.assign({ farge:{value:c}, skygge:{value:s}, tHus:U_HUS, uVask:{value:STIL.vask}, skravur:U_SKRAVUR, uStein:{value:opt.stein?1:0}, uTegl:{value:opt.tegl?1:0}, uForv:{value:opt.forv?1:0} }, THREE.UniformsUtils.clone(THREE.UniformsLib.lights)),"""
    r3 = """      uniforms:Object.assign({ farge:{value:c}, skygge:{value:s}, tHus:U_HUS, uVask:{value:STIL.vask}, skravur:U_SKRAVUR, uStein:{value:opt.stein?1:0}, uTegl:{value:opt.tegl?1:0}, uForv:{value:opt.forv?1:0}, uPanel:{value:TEKSTUR&&opt.panel?1:0}, uPuss:{value:TEKSTUR&&opt.puss?1:0} }, THREE.UniformsUtils.clone(THREE.UniformsLib.lights)),"""
    out = assert_replace(out, a3, r3, 1, "05 mat uniforms")
    changes += 1

    a4 = "      fragmentShader:GL_SOL_F+`uniform mat3 normalMatrix; uniform vec3 farge, skygge; uniform float uVask, uStein, uTegl, uForv; varying float topp; varying vec3 vp; varying vec3 lp; varying vec3 wq;"
    r4 = "      fragmentShader:GL_SOL_F+`uniform mat3 normalMatrix; uniform vec3 farge, skygge; uniform float uVask, uStein, uTegl, uForv, uPanel, uPuss; varying float topp; varying vec3 vp; varying vec3 lp; varying vec3 wq;"
    out = assert_replace(out, a4, r4, 1, "05 frag uniforms")
    changes += 1

    a5 = """        void main(){
          float tegl=uTegl, forv=uForv;
          #ifdef FARGE_ATTR
          vec3 FA=vFarge, SK=vSkygge;
          if(SK.r>1.5){ tegl=1.; SK.r-=2.; }   // flaggene fra samleren (src/07): murstein i veggen, forvitret tegltak
          if(SK.g>1.5){ forv=1.; SK.g-=2.; }"""
    r5 = """        void main(){
          float tegl=uTegl, forv=uForv, panel=uPanel, puss=uPuss;
          #ifdef FARGE_ATTR
          vec3 FA=vFarge, SK=vSkygge;
          if(SK.r>1.5){ tegl=1.; SK.r-=2.; }   // flaggene fra samleren (src/07): murstein i veggen, forvitret tegltak
          if(SK.g>1.5){ forv=1.; SK.g-=2.; }
          if(SK.b>5.5){ panel=1.; puss=1.; SK.b-=6.; }
          else if(SK.b>3.5){ puss=1.; SK.b-=4.; }
          else if(SK.b>1.5){ panel=1.; SK.b-=2.; }"""
    out = assert_replace(out, a5, r5, 1, "05 frag flags")
    changes += 1

    a6 = """              float fwy=max(fwidth(by),1e-4), fwx=max(fwidth(bx),1e-4);
              float fuge=max(1.-smoothstep(0.,fwy*1.5,min(fy,1.-fy)-0.07), 1.-smoothstep(0.,fwx*1.5,min(fx,1.-fx)-0.02));
              float vis=1.-smoothstep(0.18,0.45,max(fwy,fwx));
              c*=1.+(hh(vec2(bk,br))-0.5)*0.22*vis;
              c=mix(c, c*1.22+vec3(0.05), fuge*vis*0.6);
            }
          } else if(abs(nq.y)<0.985){"""
    r6 = """              float fwy=max(fwidth(by),1e-4), fwx=max(fwidth(bx),1e-4);
              float fuge=max(1.-smoothstep(0.,fwy*1.5,min(fy,1.-fy)-0.07), 1.-smoothstep(0.,fwx*1.5,min(fx,1.-fx)-0.02));
              float vis=1.-smoothstep(0.18,0.45,max(fwy,fwx));
              c*=1.+(hh(vec2(bk,br))-0.5)*0.22*vis;
              c=mix(c, c*1.22+vec3(0.05), fuge*vis*0.6);
            }
            if(panel>0.5){
              float py=wq.y/0.13, prad=floor(py), pfy=fract(py);
              float psk=fract(uq/1.4+0.37*hh(vec2(prad,19.)));
              float pw_y=max(fwidth(py),1e-4), pw_x=max(fwidth(psk),1e-4);
              float pvis=1.-smoothstep(0.18,0.45,max(pw_y,pw_x));
              float under=1.-smoothstep(0.,pw_y*1.4,pfy);
              float toppLys=smoothstep(0.72,0.98,pfy)*0.03;
              float bordTone=(hh(vec2(prad,41.))-0.5)*0.06;
              float skjoet=(1.-smoothstep(0.,pw_x*1.4,min(psk,1.-psk)))*step(0.72,hh(vec2(prad,53.)))*0.04;
              c*=1.+(-0.12*under+toppLys+bordTone-skjoet)*pvis;
            }
            if(puss>0.5){
              float korn=nn(wq.xz*28.0+vec2(wq.y*31.0,7.3))-0.5;
              float skjold=nn(wq.xz*0.45+vec2(wq.y*0.35,13.1))*0.65+nn(wq.xz*1.3+vec2(wq.y*1.1,2.9))*0.35-0.5;
              float fw_p=max(fwidth(wq.x*28.0)+fwidth(wq.z*28.0)+fwidth(wq.y*31.0),1e-4);
              float pvis=1.-smoothstep(0.25,0.65,fw_p);
              c*=1.+(korn*0.04+skjold*0.05)*pvis;
            }
          } else if(abs(nq.y)<0.985){"""
    out = assert_replace(out, a6, r6, 1, "05 frag panel/puss")
    changes += 1

    return out, changes


def transform_07(src: str) -> tuple[str, int]:
    changes = 0
    out = src

    a1 = "import { DATA, Q0 } from './00_oppsett.js';"
    r1 = "import { DATA, Q0, TEKSTUR } from './00_oppsett.js';"
    out = assert_replace(out, a1, r1, 1, "07 import")
    changes += 1

    a2 = """      const o=m0.userData.opt||{}, fr=o.tegl?2:0, fg=o.forv?2:0;   // murstein og forvitret tak som flagg i skyggetonen (+2), ikke egne materialer (PAG-1756)
      const F=new Float32Array(k*3), S=new Float32Array(k*3); for(let j=0;j<k;j++){ F[j*3]=c.r; F[j*3+1]=c.g; F[j*3+2]=c.b; S[j*3]=s.r+fr; S[j*3+1]=s.g+fg; S[j*3+2]=s.b; }"""
    r2 = """      const o=m0.userData.opt||{}, fr=o.tegl?2:0, fg=o.forv?2:0, fb=TEKSTUR?((o.panel?2:0)+(o.puss?4:0)):0;   // murstein og forvitret tak som flagg i skyggetonen (+2), ikke egne materialer (PAG-1756)
      const F=new Float32Array(k*3), S=new Float32Array(k*3); for(let j=0;j<k;j++){ F[j*3]=c.r; F[j*3+1]=c.g; F[j*3+2]=c.b; S[j*3]=s.r+fr; S[j*3+1]=s.g+fg; S[j*3+2]=s.b+fb; }"""
    out = assert_replace(out, a2, r2, 1, "07 samleMesh")
    changes += 1

    a3 = "{tegl:!!b.vegg_tegl}"
    r3 = "{tegl:!!b.vegg_tegl||(TEKSTUR&&!!b.vegg_tegl_lest),panel:TEKSTUR&&!!b.vegg_panel,puss:TEKSTUR&&!!b.vegg_puss}"
    out = assert_replace(out, a3, r3, 2, "07 vegg_tegl opt")
    changes += 1

    return out, changes


def main() -> None:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, ".."))

    datalag_path = os.path.join(project_root, "datalag.py")
    oppsett_path = os.path.join(project_root, "src", "00_oppsett.js")
    bygg_path = os.path.join(project_root, "src", "05_bygg.js")
    matches_07 = sorted(glob.glob(os.path.join(project_root, "src", "07_*.js")))
    assert len(matches_07) == 1, f"Forventet nøyaktig én src/07_*.js, fant {matches_07}"
    vinduer_path = matches_07[0]

    s_dl, c_dl = update_file(datalag_path, "_vm_sti", transform_datalag, "datalag.py")
    s_00, c_00 = update_file(oppsett_path, "const TEKSTUR =", transform_00, "00_oppsett.js")
    s_05, c_05 = update_file(bygg_path, "uPanel", transform_05, "05_bygg.js")
    s_07, c_07 = update_file(vinduer_path, "vegg_tegl_lest", transform_07, "07_vinduer-dører-og-porter.js")

    print(f"TEKSTUR: datalag {s_dl} ({c_dl}), 00 {s_00} ({c_00}), 05 {s_05} ({c_05}), 07 {s_07} ({c_07})")


if __name__ == "__main__":
    main()
SLUTT FIL