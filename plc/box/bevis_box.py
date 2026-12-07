"""Box evidence in one go: run the ST program for both scenarios, write the sim CSV, compare strictly.

Run: python3 bevis_box.py   -> plc/bevis/box/{st,sim}_{kodare,pall}.csv and jamforelse_box.txt
"""
import io
import sys
from contextlib import redirect_stdout
from pathlib import Path

import compare
import run_st
import sim_csv

OUT = Path(__file__).resolve().parents[1] / "bevis" / "box"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report, bad = io.StringIO(), 0
    for which in ("kodare", "pall"):
        st_csv, cycles = run_st.run(which, OUT)
        st_csv = st_csv.rename(OUT / f"st_{which}.csv")
        ref = OUT / f"sim_{which}.csv"
        sim_csv.write(sim_csv.SCENARIOS[which](), ref)
        with redirect_stdout(report):
            print(f"=== {which}: ST-programmet ({cycles} cykler) mot Python-simen, strikt ===")
            for name, ok, detail in compare.compare(which, ref, st_csv, strict=True):
                bad += not ok
                print(f"{'OK  ' if ok else 'FEL '} {name}  [{detail}]")
            print()
    text = report.getvalue() + f"TOTALT: {'ALLA OK' if bad == 0 else f'{bad} FEL'}\n"
    (OUT / "jamforelse_box.txt").write_text(text)
    print(text)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
