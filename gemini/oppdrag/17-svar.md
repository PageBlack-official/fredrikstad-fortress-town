La til «front»-fasaden (mot Torvgaten) med 12 vinduer, tofløyet dør med overlys, steintrapp, blågrå fyllingsport og 5 hvite lisener (felt med u0/u1/z0/z1 og farge [240, 238, 230]), samt rettet-feltet på fasaden uten å røre gavlen eller godkjenningen.
datalag.py har én felles sokkel-høyde (h) for hele huset og støtter ikke å kutte ut eller trappe ned grunnmuren lokalt ved portfaget eller døra.   bnr-193867588.json.txt+ 4Python# FIL: oppdrag/17-legg-inn.py
import json
import os


def finn_husark_sti():
    skript_mappe = os.path.dirname(os.path.abspath(__file__))
    kandidater = [
        os.path.normpath(os.path.join(skript_mappe, "..", "..", "gemini-ligner", "kilder", "husark", "bnr-193867588.json")),
        os.path.normpath(os.path.join(os.getcwd(), "..", "gemini-ligner", "kilder", "husark", "bnr-193867588.json")),
    ]
    for sti in kandidater:
        if os.path.exists(sti):
            return sti
    return kandidater[0]


def bygg_elementer():
    elementer = []

    # Kjellervinduer i grunnmuren
    for u in (3.14, 5.99):
        elementer.append({
            "form": "vindu",
            "type": "krysspost",
            "u": u,
            "z": 0.25,
            "b": 0.8,
            "h": 0.6,
            "merknad": "kjellervindu i grunnmuren",
        })

    # 1. etasje, vinduer med sprosser
    for u in (2.00, 4.82, 13.48, 16.58):
        elementer.append({
            "form": "vindu",
            "type": "sprosser",
            "u": u,
            "z": 2.08,
            "b": 1.2,
            "h": 1.8,
            "merknad": "1. etasje",
        })

    # 2. etasje, vinduer med sprosser
    for u in (2.00, 4.82, 9.25, 13.48, 16.58, 19.79):
        elementer.append({
            "form": "vindu",
            "type": "sprosser",
            "u": u,
            "z": 4.96,
            "b": 1.2,
            "h": 1.6,
            "merknad": "2. etasje",
        })

    # Dør med overlys
    elementer.append({
        "form": "dor",
        "type": "tofloyet_overlys",
        "u": 9.2,
        "z": 0.6,
        "b": 1.3,
        "h": 2.8,
        "farge": [85, 88, 92],
        "merknad": "tofløyet fyllingsdør med overlys og sprosser, hvit omramming",
    })

    # Steintrapp under døra
    elementer.append({
        "form": "trapp",
        "u": 9.2,
        "z": 0.6,
        "b": 1.9,
        "dyp": 1.2,
        "trinn": 4,
        "farge": "sokkel",
        "merknad": "steintrapp med fire trinn opp til terskelen",
    })

    # Stor blågrå fyllingsport til høyre
    elementer.append({
        "form": "fyllingsport",
        "u": 19.95,
        "z": 0.0,
        "b": 2.5,
        "h": 3.1,
        "farge": [92, 110, 122],
        "felt_farge": [114, 130, 140],
        "merknad": "tofløyet blågrå port med fyllinger, står på bakken",
    })

    # Hvite lisener (felt med u0, u1, z0, z1 i husets listverk [240, 238, 230])
    listverk = [240, 238, 230]
    for u, z0 in ((0.1, 1.4), (6.5, 1.4), (11.15, 1.4), (18.3, 0.0), (21.7, 0.0)):
        elementer.append({
            "form": "felt",
            "u0": round(u - 0.11, 3),
            "u1": round(u + 0.11, 3),
            "z0": z0,
            "z1": 7.0,
            "farge": listverk,
            "merknad": "hvit lisen",
        })

    return elementer


def main():
    sti = finn_husark_sti()
    with open(sti, encoding="utf-8") as f:
        ark = json.load(f)

    elementer = bygg_elementer()
    ny_front = {
        "navn": "front",
        "vender": "N, mot Torvgaten",
        "venstre": [-7.65, 44.34],
        "hoyre": [-27.96, 52.3],
        "bilde": "v0c",
        "rettet": {
            "av": "Vegar",
            "dato": "2026-12-01",
            "grunn": "Vegar 01.12.2026: fronten var feil tegnet (aldri lest). Lest av Gemini fra Street View mai 2024, målt med husark_maal.",
        },
        "elementer": elementer,
    }

    fasader = ark.setdefault("fasader", [])
    erstattet = False
    for idx, fasade in enumerate(fasader):
        if fasade.get("navn") == "front":
            fasader[idx] = ny_front
            erstattet = True
            break
    if not erstattet:
        fasader.append(ny_front)

    with open(sti, "w", encoding="utf-8") as f:
        json.dump(ark, f, ensure_ascii=False, indent=1)
        f.write("\n")

    ant_vinduer = sum(1 for e in elementer if e.get("form") == "vindu")
    ant_dorer = sum(1 for e in elementer if e.get("form") == "dor")
    ant_porter = sum(1 for e in elementer if e.get("form") in ("port", "fyllingsport"))
    ant_trapper = sum(1 for e in elementer if e.get("form") == "trapp")
    ant_felt = sum(1 for e in elementer if e.get("form") == "felt")
    totalt = len(elementer)

    print(
        f"FRONT LAGT INN: {totalt} elementer "
        f"({ant_vinduer} vinduer, {ant_dorer} dører, {ant_porter} porter, {ant_trapper} trapper, {ant_felt} felt)."
    )


if __name__ == "__main__":
    main()
# SLUTT FIL
