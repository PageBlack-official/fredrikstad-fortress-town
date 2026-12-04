Tegneren 09_murer-plankegjerder-og-voller.js tegner både plankegjerde og plankeport som en enkel kasse (BoxGeometry) med fast tabellfarge FG[art], og viser ikke døråpning, terskel eller egen farge på gjerde/port.
Jeg legger likevel inn gj-vegar-59b-2 (plankeport, 0,9 m ytterst mot 59A) med h: 1.9, b: 0.9 og husets veggfarge, mens gj-vegar-59b-1 (plankegjerde, h: 2.3) avsluttes der døra starter.
Skriptet henter bnr-193991718 og veggfargen dynamisk fra datalag.alle() og oppdaterer ../../gemini-ligner/data/rettelser.json idempotent.   09_murer-plankegjerder-og-voller.js.txt+ 4Python# FIL: oppdrag/18-rettelser.py
import json
import math
import os
import sys

HVEM = "Vegar"
DATO = "2026-12-01"
GRUNN_PREFIKS = "Vegar 01.12.2026 (Torvgaten 59B):"
BYGG_ID = "bnr-193991718"
SKJUL_ID = "pb-33"
GJERDE_ID = "gj-vegar-59b-1"
DOER_GJERDE_ID = "gj-vegar-59b-2"

P_START = [-17.85, 57.3]
P_SLUTT = [-13.2, 56.4]
DOER_BREDDE = 0.9
DOER_HOEYDE = 1.9
GJERDE_HOEYDE = 2.3
TERSKEL_Z = 0.3
DOER_FARGE = "#1c1c1e"


def hoved():
    her = os.path.dirname(os.path.abspath(__file__))
    ligner_rot = os.path.abspath(os.path.join(her, "..", "..", "gemini-ligner"))
    rettelser_sti = os.path.join(ligner_rot, "data", "rettelser.json")

    if ligner_rot not in sys.path:
        sys.path.insert(0, ligner_rot)
    import datalag

    alle_data = datalag.alle()
    bygg_liste = alle_data.get("bygg") or []
    bygg_59b = next((b for b in bygg_liste if b.get("id") == BYGG_ID), None)
    if bygg_59b is None:
        raise SystemExit(f"Fant ikke {BYGG_ID} i datalag.alle()")

    veggfarge = list(bygg_59b["vegg"])
    vind_original = json.loads(json.dumps(bygg_59b.get("vind") or []))

    # Finn døra på gavlen mot gata (typ == 1 nær [-20.14, 58.34])
    doer_idx = None
    beste_dist = float("inf")
    for idx, el in enumerate(vind_original):
        if len(el) > 9 and el[9] == 1:
            d = math.hypot(el[0] - (-20.14), el[1] - 58.34)
            if d < beste_dist:
                beste_dist = d
                doer_idx = idx
    if doer_idx is None:
        raise SystemExit(f"Fant ikke dør (typ=1) på {BYGG_ID}")

    ny_vind = json.loads(json.dumps(vind_original))
    d_el = ny_vind[doer_idx]
    doer_bredde_m = float(d_el[7])
    gammel_z_midt = float(d_el[2])
    gammel_h = float(d_el[8])
    gammel_topp = gammel_z_midt + gammel_h / 2.0

    ny_h = round(gammel_topp - TERSKEL_Z, 2)
    ny_z_midt = round(TERSKEL_Z + ny_h / 2.0, 2)

    base_vektor = list(d_el[:12])
    base_vektor[2] = ny_z_midt
    base_vektor[8] = ny_h
    ny_vind[doer_idx] = base_vektor + [DOER_FARGE]

    trapp = {
        "x": round(float(d_el[0]), 2),
        "y": round(float(d_el[1]), 2),
        "n": [round(float(d_el[5]), 4), round(float(d_el[6]), 4)],
        "b": round(doer_bredde_m + 0.4, 2),
        "h": TERSKEL_Z,
        "dyp": 0.6,
        "trinn": 2,
        "farge": [140, 138, 134],
        "skygge": None,
        "stein": True,
        "rekkverk": None,
    }

    # Del gjerdelinja fra P_START til P_SLUTT så de siste 0,9 m mot 59A blir egen dør/port
    dx = P_SLUTT[0] - P_START[0]
    dy = P_SLUTT[1] - P_START[1]
    linje_lengde = math.hypot(dx, dy)
    if linje_lengde <= DOER_BREDDE:
        raise SystemExit("Gjerdelinja er kortere enn dørbredden")
    ux, uy = dx / linje_lengde, dy / linje_lengde
    p_knekk = [
        round(P_SLUTT[0] - ux * DOER_BREDDE, 2),
        round(P_SLUTT[1] - uy * DOER_BREDDE, 2),
    ]

    grunn_1 = (
        f"{GRUNN_PREFIKS} «Torvgaten 59b skal ha sort dør og lav steintrapp.» "
        f"Sort dør ({DOER_FARGE}) løftet til terskel {TERSKEL_Z} m med bevart topp."
    )
    grunn_trapp = (
        f"{GRUNN_PREFIKS} «Torvgaten 59b skal ha sort dør og lav steintrapp.» "
        f"Lav steintrapp i naturstein/grå med 2 trinn og høyde {TERSKEL_Z} m under døra."
    )
    grunn_skjul = (
        f"{GRUNN_PREFIKS} «Til høyre for denne adressen er det et høyt gjerde med samme farge som huset, "
        f"ikke buet gjerde som i dag.» Skjuler {SKJUL_ID} mellom 59B og 59A."
    )
    grunn_gjerde = (
        f"{GRUNN_PREFIKS} «Til høyre for denne adressen er det et høyt gjerde med samme farge som huset, "
        f"ikke buet gjerde som i dag.» Høyt plankegjerde ({GJERDE_HOEYDE} m) i husets veggfarge."
    )
    grunn_doer_gjerde = (
        f"{GRUNN_PREFIKS} «Helt til høyre i dette høye gjerdet er det en liten dør skåret inn i gjerdet.» "
        f"Lagt inn som kort plankeport ({DOER_BREDDE} m x {DOER_HOEYDE} m) ytterst mot 59A."
    )
    kilde = "Vegar (eier av kartet, bor i byen) + Street View mai 2024 (Torvgaten mot torvet)"

    nye_linjer = [
        {
            "emne": "bygg",
            "id": BYGG_ID,
            "op": "sett",
            "felt": "vind",
            "verdi": ny_vind,
            "hvem": HVEM,
            "dato": DATO,
            "grunn": grunn_1,
            "kilde": kilde,
        },
        {
            "emne": "bygg",
            "id": BYGG_ID,
            "op": "sett",
            "felt": "trapper",
            "verdi": [trapp],
            "hvem": HVEM,
            "dato": DATO,
            "grunn": grunn_trapp,
            "kilde": kilde,
        },
        {
            "emne": "bygg",
            "id": SKJUL_ID,
            "op": "skjul",
            "hvem": HVEM,
            "dato": DATO,
            "grunn": grunn_skjul,
            "kilde": kilde,
        },
        {
            "emne": "gjerder",
            "id": GJERDE_ID,
            "op": "ny",
            "verdi": {
                "id": GJERDE_ID,
                "typ": "gjerde",
                "art": "plankegjerde",
                "p": [P_START, p_knekk],
                "h": GJERDE_HOEYDE,
                "farge": veggfarge,
                "grunn": grunn_gjerde,
                "kilde": kilde,
            },
            "hvem": HVEM,
            "dato": DATO,
            "grunn": grunn_gjerde,
            "kilde": kilde,
        },
        {
            "emne": "gjerder",
            "id": DOER_GJERDE_ID,
            "op": "ny",
            "verdi": {
                "id": DOER_GJERDE_ID,
                "typ": "gjerde",
                "art": "plankeport",
                "p": [p_knekk, P_SLUTT],
                "h": DOER_HOEYDE,
                "b": DOER_BREDDE,
                "farge": veggfarge,
                "grunn": grunn_doer_gjerde,
                "kilde": kilde,
            },
            "hvem": HVEM,
            "dato": DATO,
            "grunn": grunn_doer_gjerde,
            "kilde": kilde,
        },
    ]

    with open(rettelser_sti, "r", encoding="utf-8") as f:
        eksisterende = json.load(f)

    noekler_som_erstattes = {
        (linje.get("id"), linje.get("felt")) for linje in nye_linjer
    }

    filtrert = [
        r for r in eksisterende
        if not (
            (r.get("id"), r.get("felt")) in noekler_som_erstattes
            and str(r.get("grunn", "")).startswith(GRUNN_PREFIKS)
        )
    ]

    oppdatert = filtrert + nye_linjer

    with open(rettelser_sti, "w", encoding="utf-8") as f:
        f.write(
            "[\n"
            + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in oppdatert)
            + "\n]\n"
        )

    print(f"RETTELSER 59B: {len(nye_linjer)} linjer lagt inn (dør, trapp, skjul pb-33, gjerde, dør i gjerdet).")


if __name__ == "__main__":
    hoved()
# SLUTT FIL
