[VERIFISERT] Skriptet oppdrag/23-legg-inn.py oppdaterer datalag.py (x['markiser'] og x['mobler'] i legg_paa_husark), src/07_vinduer-dører-og-porter.js (tegning av markiser og kafébord/stoler med mat(...), legg(...) og fasOff/fot) og kilder/husark/bnr-193867987.json på en idempotent måte.
[VERIFISERT] Foto v6 viser 8 bord langs gatefasaden øst for hjørnet, og v7 viser 2 bord ved vestgavlen (med fri passasje ved inngangen i hjørnet).
[GJETTET] Nøyaktige u-posisjoner for kafébordene og nøyaktige lokale rotasjoner for stoler/bord langs gatefasaden er tilpasset langs fasadelengden (14,9 m og 10,1 m) uten å blokkere hjørneinngangen.   bnr-193867987.json.txt+ 4Python# FIL: oppdrag/23-legg-inn.py
"""Legger inn markiser og uteservering for Mormors café (bnr-193867987) i:
- kilder/husark/bnr-193867987.json
- datalag.py
- src/07_vinduer-dører-og-porter.js

Idempotent: kan kjøres flere ganger uten å duplisere data eller kodeendringer."""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path


KILDE_TEKST = "Street View mai 2024 (v6, v7), Vegar 02.12.2026: bord og stoler som fotoet, markiser"

MARKISE_FARGE = [72, 74, 78]
MOBEL_FARGE = [128, 132, 134]


def finn_rot_og_stier() -> tuple[Path, Path, Path, Path]:
    """Finner gemini-ligner/ fra oppdrag/23-legg-inn.py sin plassering."""
    skript_dir = Path(__file__).resolve().parent
    rot = (skript_dir / ".." / ".." / "gemini-ligner").resolve()
    if not rot.exists():
        # Fallback dersom skriptet kjøres fra en annen mappe i arbeidsområdet
        kandidat = Path.cwd()
        for p in [kandidat, *kandidat.parents]:
            if (p / "gemini-ligner").is_dir():
                rot = (p / "gemini-ligner").resolve()
                break
    datalag_fil = rot / "datalag.py"
    src07_fil = rot / "src" / "07_vinduer-dører-og-porter.js"
    husark_fil = rot / "kilder" / "husark" / "bnr-193867987.json"
    for f in (datalag_fil, src07_fil, husark_fil):
        if not f.exists():
            raise SystemExit(f"Mangler påkrevd fil: {f}")
    return rot, datalag_fil, src07_fil, husark_fil


def bygg_mormors_elementer(ark: dict) -> tuple[list[dict], list[dict], int, int]:
    """Bygger markiser og kafebord for gatefasade og vestgavl basert på arket og v6/v7."""
    fasader = {f["navn"]: f for f in (ark.get("fasader") or [])}
    gate = fasader.get("gatefasade")
    vest = fasader.get("vestgavl")
    if not gate or not vest:
        raise SystemExit("Fant ikke 'gatefasade' eller 'vestgavl' i bnr-193867987.json")

    def vinduer_paa(fasade: dict) -> list[dict]:
        return [e for e in (fasade.get("elementer") or []) if e.get("form") == "vindu"]

    gate_vinduer = vinduer_paa(gate)
    vest_vinduer = vinduer_paa(vest)

    def finn_vindu(vinduer: list[dict], u_maal: float, fallback_b: float) -> float:
        if not vinduer:
            return round(fallback_b + 0.3, 2)
        naermest = min(vinduer, key=lambda v: abs(float(v["u"]) - u_maal))
        return round(float(naermest["b"]) + 0.3, 2)

    # 4 markiser: gatefasade u 4,47 og 6,94; vestgavl u 3,3 og 5,66
    gate_markiser = [
        {
            "form": "markise",
            "u": 4.47,
            "z": 3.3,
            "b": finn_vindu(gate_vinduer, 4.47, 2.0),
            "ut": 0.9,
            "fall": 0.8,
            "farge": list(MARKISE_FARGE),
            "merknad": "mørk grå markise over butikkvindu ved u=4,47 mot Voldportgaten (v6, v7)",
            "kilde": KILDE_TEKST,
        },
        {
            "form": "markise",
            "u": 6.94,
            "z": 3.3,
            "b": finn_vindu(gate_vinduer, 6.94, 1.96),
            "ut": 0.9,
            "fall": 0.8,
            "farge": list(MARKISE_FARGE),
            "merknad": "mørk grå markise over butikkvindu ved u=6,94 mot Voldportgaten (v6, v7)",
            "kilde": KILDE_TEKST,
        },
    ]

    vest_markiser = [
        {
            "form": "markise",
            "u": 3.3,
            "z": 3.3,
            "b": finn_vindu(vest_vinduer, 3.3, 2.2),
            "ut": 0.9,
            "fall": 0.8,
            "farge": list(MARKISE_FARGE),
            "merknad": "mørk grå markise over butikkvindu ved u=3,3 mot Raadhusgaten (v7)",
            "kilde": KILDE_TEKST,
        },
        {
            "form": "markise",
            "u": 5.66,
            "z": 3.3,
            "b": finn_vindu(vest_vinduer, 5.66, 1.85),
            "ut": 0.9,
            "fall": 0.8,
            "farge": list(MARKISE_FARGE),
            "merknad": "mørk grå markise over butikkvindu ved u=5,66 mot Raadhusgaten (v7)",
            "kilde": KILDE_TEKST,
        },
    ]

    # Uteservering:
    # Langs gatefasaden (14,9 m): hjørneåpningen ligger ca. u 0..1,4; v6 viser ~8 små kafébord langs veggen østover.
    # Plassert fra u=2,4 til u=13,6 (8 bord) ca. 1,0 m fra veggen, hvert med 2 stoler.
    gate_u_verdier = [2.4, 4.0, 5.6, 7.2, 8.8, 10.4, 12.0, 13.6]
    gate_bord = [
        {
            "form": "kafebord",
            "u": u_val,
            "ut": 1.0,
            "stoler": 2,
            "farge": list(MOBEL_FARGE),
            "merknad": f"lite grått kafébord med 2 stoler langs gatefasaden ved u={u_val} (v6)",
            "kilde": KILDE_TEKST,
        }
        for u_val in gate_u_verdier
    ]

    # Ved vestgavlen (10,1 m): hjørneåpningen ligger mot høyre ende (u ~ 7,75..10,1); v7 viser 2 bord ved gavlen.
    vest_u_verdier = [2.6, 4.7]
    vest_bord = [
        {
            "form": "kafebord",
            "u": u_val,
            "ut": 1.0,
            "stoler": 2,
            "farge": list(MOBEL_FARGE),
            "merknad": f"lite grått kafébord med 2 stoler ved vestgavlen ved u={u_val} (v7)",
            "kilde": KILDE_TEKST,
        }
        for u_val in vest_u_verdier
    ]

    for f in ark.get("fasader") or []:
        eksisterende = [
            e for e in (f.get("elementer") or [])
            if e.get("form") not in ("markise", "kafebord")
        ]
        if f.get("navn") == "gatefasade":
            f["elementer"] = eksisterende + gate_markiser + gate_bord
        elif f.get("navn") == "vestgavl":
            f["elementer"] = eksisterende + vest_markiser + vest_bord
        else:
            f["elementer"] = eksisterende

    alle_markiser = gate_markiser + vest_markiser
    alle_bord = gate_bord + vest_bord
    antall_stoler = sum(int(b.get("stoler") or 0) for b in alle_bord)
    return alle_markiser, alle_bord, len(alle_bord), antall_stoler


def oppdater_husark(husark_fil: Path) -> tuple[int, int, int]:
    """Oppdaterer bnr-193867987.json og returnerer (ant_markiser, ant_bord, ant_stoler)."""
    ark = json.loads(husark_fil.read_text(encoding="utf-8"))
    markiser, bord, ant_bord, ant_stoler = bygg_mormors_elementer(ark)
    husark_fil.write_text(
        json.dumps(ark, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    return len(markiser), ant_bord, ant_stoler


def erstatt_enkel(tekst: str, gammel: str, ny: str, etikett: str) -> str:
    """Erstatter nøyaktig én forekomst av gammel med ny, eller lar være hvis ny allerede finnes."""
    if ny in tekst and gammel not in tekst:
        return tekst
    antall = tekst.count(gammel)
    if antall != 1:
        raise AssertionError(f"{etikett}: forventet 1 forekomst av ankertekst, fant {antall}")
    return tekst.replace(gammel, ny, 1)


def oppdater_datalag(datalag_fil: Path) -> bool:
    """Fører videre 'markise' og 'kafebord' til x['markiser'] og x['mobler'] i legg_paa_husark."""
    original = datalag_fil.read_text(encoding="utf-8")
    tekst = original

    anker_init = "        vind, front, trapper, felt, ramper = [], [], [], [], []"
    ny_init = "        vind, front, trapper, felt, ramper, markiser, mobler = [], [], [], [], [], [], []"
    if ny_init not in tekst:
        tekst = erstatt_enkel(tekst, anker_init, ny_init, "datalag initialisering")

    anker_rampe = (
        "                elif e['form'] == 'rampe':\n"
        "                    # rampe fra en åpning ned til bakken (PAG-1756, vestgavlen på Tøihuset): plankedekke med tverrlister på stolper\n"
        "                    ramper.append(dict(x=round(px, 2), y=round(py, 2), n=[round(nx, 4), round(ny, 4)], b=e['b'], z=e['z'], lengde=e['lengde'],\n"
        "                                       farge=e.get('farge', [118, 110, 100])))"
    )
    ny_markise_mobel = (
        anker_rampe
        + "\n"
        + "                elif e['form'] == 'markise':\n"
        + "                    markiser.append(dict(x=round(px, 2), y=round(py, 2), n=[round(nx, 4), round(ny, 4)],\n"
        + "                                       z=float(e.get('z', 3.3)), b=float(e.get('b', 1.8)),\n"
        + "                                       ut=float(e.get('ut', 0.9)), fall=float(e.get('fall', 0.8)),\n"
        + "                                       farge=list(e.get('farge') or [72, 74, 78])))\n"
        + "                elif e['form'] == 'kafebord':\n"
        + "                    mobler.append(dict(x=round(px, 2), y=round(py, 2), n=[round(nx, 4), round(ny, 4)],\n"
        + "                                     ut=float(e.get('ut', 1.0)), stoler=int(e.get('stoler', 2)),\n"
        + "                                     farge=list(e.get('farge') or [128, 132, 134])))"
    )
    if "elif e['form'] == 'markise':" not in tekst:
        tekst = erstatt_enkel(tekst, anker_rampe, ny_markise_mobel, "datalag element-grener")

    anker_tilord = (
        "        if ramper:\n"
        "            x['ramper'] = ramper"
    )
    ny_tilord = (
        anker_tilord
        + "\n"
        + "        if markiser:\n"
        + "            x['markiser'] = markiser\n"
        + "        if mobler:\n"
        + "            x['mobler'] = mobler"
    )
    if "x['markiser'] = markiser" not in tekst:
        tekst = erstatt_enkel(tekst, anker_tilord, ny_tilord, "datalag tilordning på bygg")

    if tekst != original:
        datalag_fil.write_text(tekst, encoding="utf-8")
        return True
    return False


JS_BLOKK = """  // markiser over vinduer/fasader (bnr-193867987 / husark): skrå duk + forkappe + sidetrekanter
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
  });"""


def oppdater_src07(src07_fil: Path) -> bool:
    """Legger inn tegning av b.markiser og b.mobler ved husbyggingen i src/07_vinduer-dører-og-porter.js."""
    original = src07_fil.read_text(encoding="utf-8")
    if "if(b.markiser && !dim)" in original and "if(b.mobler && !dim)" in original:
        return False

    anker = (
        "  if(b.vind && b.vind.length && !dim){ const vind=FG ? b.vind.map(v=>{ const o=fasOff(v[0],v[1]); if(!o) return v; const w=v.slice(); w[2]=v[2]+o; return w; }) : b.vind;   // fot per fasade (PAG-1778)\n"
        "    const vd=vindusData(vind, spesiell?-1:i, b, spesiell?0:fot); if(spesiell) grp.add(lagVinduer([vd])); else vinduSamling.push(vd); }"
    )
    ny_tekst = erstatt_enkel(original, anker, anker + "\n" + JS_BLOKK, "src/07 husbygging")
    src07_fil.write_text(ny_tekst, encoding="utf-8")
    return True


def main() -> None:
    _, datalag_fil, src07_fil, husark_fil = finn_rot_og_stier()
    ant_markiser, ant_bord, ant_stoler = oppdater_husark(husark_fil)
    endret_dl = oppdater_datalag(datalag_fil)
    endret_s7 = oppdater_src07(src07_fil)
    status = "rettet" if (endret_dl or endret_s7) else "allerede rettet"
    print(
        f"MORMORS: {ant_markiser} markiser, {ant_bord} bord ({ant_stoler} stoler) lagt i arket; "
        f"datalag.py og src/07 {status}."
    )


if __name__ == "__main__":
    main()
# SLUTT FIL
