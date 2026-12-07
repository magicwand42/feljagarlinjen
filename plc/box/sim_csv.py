"""Signal log (CSV) from the Python reference sim in demo/sim.py. The PLC writes the same columns (st/PRG_Log.st).

Run: python3 sim_csv.py kodare|pall OUT.csv
"""
import csv
import sys
from pathlib import Path

DEMO = Path(__file__).resolve().parents[2] / "demo"
sys.path.insert(0, str(DEMO))
import sim  # noqa: E402

MACHINES = sim.MACHINES  # fyllare, inspektion, etiketterare, kodare, packare, palletiserare (GVL_Line order)
COLUMNS = ["t_s"] + [f"{m}_{c}" for m in MACHINES for c in ("state", "sub", "speed", "flow")] + ["b1", "b2", "b3", "out"]
SPEED = {"snabb": "FAST", "medel": "MEDIUM", "långsam": "SLOW"}
SCENARIOS = {"kodare": sim.scenario_kodare, "pall": sim.scenario_palletiserare}


def rows(result):
    for s in result["steps"]:
        row = [f"{s['t']:g}"]
        for m in MACHINES:
            state, sub, speed, flow = s["m"][m]
            row += [state, sub, SPEED[speed], repr(flow)]
        row += [repr(b) for b in s["b"]] + [repr(s["out"])]
        yield row


def write(result, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows(rows(result))


if __name__ == "__main__":
    which, out = sys.argv[1], sys.argv[2]
    write(SCENARIOS[which](), out)
    print(f"skrev {out}")
