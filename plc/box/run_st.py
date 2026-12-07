"""Run the PLC program (plc/st/*.st) on the box with st_interp, like MainTask would, and get its CSV.

The PLC keeps the log rows in GVL_Log.aRow (no file library). Like the run script on Anton's PC, this reads
aSeg (3 segments per line, 1..diRows) after xDone and writes them as a CSV file.

Run: python3 run_st.py kodare|pall OUTDIR      -> OUTDIR/fjl_kodare.csv or fjl_pall.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from st_interp import Machine  # noqa: E402

ST_DIR = Path(__file__).resolve().parents[1] / "st"
SCENARIO = {"normal": 0, "kodare": 1, "pall": 2}
CSV_NAME = {0: "fjl_normal.csv", 1: "fjl_kodare.csv", 2: "fjl_pall.csv"}


def run(which, outdir, st_dir=ST_DIR, jitter_ms=lambda n: 0, max_cycles=5000):
    """Cycle n starts at n * 1000 ms + jitter_ms(n), like a 1000 ms cyclic task. TON reads that clock;
    the plant model always steps T_STEP = 1 s per cycle."""
    vm = Machine(sorted(Path(st_dir).glob("*.st")))
    run_gvl = vm.globals["GVL_Run"]
    vm.cycle(now_ms=0)                           # one idle cycle before start, like after login + start
    run_gvl["iScenario"] = SCENARIO[which]       # what the run script writes online
    run_gvl["xStart"] = True
    for n in range(max_cycles):
        vm.cycle(now_ms=(n + 1) * 1000 + jitter_ms(n))
        if run_gvl["xDone"]:
            break
    else:
        raise RuntimeError("xDone kom aldrig")
    assert not run_gvl["xLogError"], "xLogError = TRUE"
    log = vm.globals["GVL_Log"]
    rows = ["".join(log["aSeg"][3 * i - 2 + k] for k in range(3)) for i in range(1, log["diRows"] + 1)]
    path = Path(outdir) / CSV_NAME[SCENARIO[which]]
    path.write_bytes(("\n".join(rows) + "\n").encode("latin-1"))
    return path, n + 1


if __name__ == "__main__":
    path, cycles = run(sys.argv[1], sys.argv[2])
    print(f"skrev {path} efter {cycles} cykler")
