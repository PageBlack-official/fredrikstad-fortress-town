[GJETTET] Ingen av de seks vedlagte filene tegner tre myke, kremhvite sekskanter akkurat der.
Sikkerhetsnivå: gjetning (manglende kildefiler og etterbehandling/annet lag er ikke vedlagt).
[VERIFISERT] Mangler blant annet 00_oppsett.js, 02_lys.js, 05_bygg.js, 07_*, øvrige src/*.js (inkludert etterbehandling/skjermrom/andre lag) og data/-filene.
Skriptet søker i ../../gemini-ligner/src/ (og ev. data/) etter koordinater nær [-219, -129] og potensielle tegnekall/shadere/objekter.   03_bakke-vann-grønt.js.txt+ 4Python# FIL: oppdrag/21-striper.py
from pathlib import Path
import json
import re


def finn_rot(start: Path) -> tuple[Path, Path]:
    src_dir = (start / "../../gemini-ligner/src").resolve()
    repo_dir = src_dir.parent
    return src_dir, repo_dir


def sok_i_src(src_dir: Path, cx: float = -219.0, cy: float = -129.0, rad: float = 25.0) -> None:
    if not src_dir.exists():
        print(f"Fant ikke src-mappe: {src_dir}")
        return

    js_filer = sorted(src_dir.rglob("*.js"))
    print(f"Fant {len(js_filer)} .js-filer i {src_dir}")

    num_re = re.compile(r"[-+]?\d+(?:\.\d+)?")
    nokkelord = [
        "provianth", "kanon", "plattform", "skraan", "skråning", "strand",
        "decal", "sprite", "blur", "smoothstep", "fwidth", "post", "pass",
        "etterbehand", "strek", "stripe", "sekskant", "hexagon", "terreng",
    ]

    for fil in js_filer:
        tekst = fil.read_text(encoding="utf-8", errors="replace")
        treff_linjer = []
        for linjenr, linje in enumerate(tekst.splitlines(), start=1):
            lav = linje.lower()
            if any(k in lav for k in nokkelord):
                treff_linjer.append((linjenr, "nøkkelord", linje.strip()))
                continue
            tall = [float(x) for x in num_re.findall(linje)]
            for i in range(len(tall) - 1):
                x, y = tall[i], tall[i + 1]
                if abs(x - cx) <= rad and abs(y - cy) <= rad:
                    treff_linjer.append((linjenr, f"nær ({x},{y})", linje.strip()))
                    break
        if treff_linjer:
            print(f"\n--- {fil.relative_to(src_dir)} ({len(treff_linjer)} treff) ---")
            for nr, grunn, snutt in treff_linjer[:25]:
                print(f"  L{nr} [{grunn}]: {snutt[:140]}")


def sjekk_data_omraade(repo_dir: Path, cx: float = -219.0, cy: float = -129.0, rad: float = 25.0) -> None:
    data_dir = repo_dir / "data"
    if not data_dir.exists():
        print(f"\nIngen data-mappe funnet ved {data_dir}")
        return

    def skann(obj, sti=""):
        if isinstance(obj, list):
            if (
                len(obj) >= 2
                and all(isinstance(v, (int, float)) for v in obj[:2])
                and abs(obj[0] - cx) <= rad
                and abs(obj[1] - cy) <= rad
            ):
                print(f"  data {sti}: {obj[:4]}")
            for idx, item in enumerate(obj):
                skann(item, f"{sti}[{idx}]")
        elif isinstance(obj, dict):
            for k, v in obj.items():
                skann(v, f"{sti}.{k}" if sti else k)

    print(f"\nSkann av JSON-filer i {data_dir} innen +/-{rad}m fra ({cx}, {cy}):")
    for jf in sorted(data_dir.rglob("*.json"))[:20]:
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
            print(f"[{jf.name}]")
            skann(data)
        except Exception as e:
            print(f"[{jf.name}] feil ved lesing: {e}")


def main() -> None:
    her = Path(__file__).resolve().parent
    src_dir, repo_dir = finn_rot(her)
    sok_i_src(src_dir)
    sjekk_data_omraade(repo_dir)


if __name__ == "__main__":
    main()
# SLUTT FIL
