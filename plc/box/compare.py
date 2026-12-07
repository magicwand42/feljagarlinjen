"""Compare a PLC signal log (CSV) with the Python sim's CSV. Criteria and tolerances: plc/JAMFORELSE.md.

Run: python3 compare.py kodare|pall REF.csv PLC.csv [--strict]
  --strict  box run (ST interpreter): same steps, events at the same second, values within the sim's rounding.
  default   CODESYS run: events within TOL_T seconds (task jitter on Windows), levels within the matching amount.
Exit code 0 = all criteria OK.
"""
import csv
import sys

MACHINES = ["fyllare", "inspektion", "etiketterare", "kodare", "packare", "palletiserare"]
LABEL = {"fyllare": "Fyllare+Kapsylerare", "inspektion": "Inspektion", "etiketterare": "Etiketterare",
         "kodare": "Kodare", "packare": "Packare", "palletiserare": "Palletiserare"}
MAX_RATE = 44200 / 3600          # fastest machine, bottles/s (palletiser, R par.1 Table 1 [S3])
TOL_T = 2                        # s, DESIGNVAL: allowed event shift on the real PLC
TOL = {  # name: (strict, default)
    "event_s": (0, TOL_T),
    "level": (0.06, TOL_T * MAX_RATE),        # sim rounds levels to 0.1 -> max 0.05
    "flow": (0.0006, None),                   # sim rounds flow to 0.001; default: not compared row by row
    "out_rel": (None, 0.01),                  # default: total produced within 1 %
    "out_abs": (0.06, None),
}
S3_REL = 0.10                    # +-10 %, DESIGNVAL (V2 par.3.4 / par.7.6)
FAULT_START = 120.0
FAULT_END = {"kodare": 120.0 + 360.0, "pall": 120.0 + 600.0}   # PARAMETRAR.md


def load(path):
    with open(path, newline="", encoding="latin-1") as f:
        r = list(csv.reader(f))
    return r[0], [dict(zip(r[0], row)) for row in r[1:] if row]


def events(rows):
    """(t, machine, text) like the demo log: state changes and speed changes while in EXECUTE."""
    out, prev = [], None
    for row in rows:
        t = float(row["t_s"])
        if prev is not None:
            for m in MACHINES:
                s, sub, spd = row[f"{m}_state"], row[f"{m}_sub"], row[f"{m}_speed"]
                ps, psub, pspd = prev[f"{m}_state"], prev[f"{m}_sub"], prev[f"{m}_speed"]
                if (s, sub) != (ps, psub):
                    word = {"HELD": "Held", "SUSPENDED": "Suspended", "UNHOLDING": "Unholding",
                            "UNSUSPENDING": "Unsuspending", "EXECUTE": "Execute"}.get(s, s)
                    out.append((t, m, f"{LABEL[m]}: {word}" + (f" / {sub}" if sub else "")))
                if spd != pspd and s == ps == "EXECUTE":
                    out.append((t, m, f"{LABEL[m]}: hastighet {spd}"))
        prev = row
    return out


def when(evs, text, after=0.0):
    hits = [t for t, _, x in evs if x == text and t >= after]
    return hits[0] if hits else None


def s3_checks(which, evs):
    """Source checks on ONE log, independent of the sim (same as demo/test_sim.py)."""
    res = []
    t_fix = FAULT_END[which]
    if which == "kodare":
        eti = when(evs, "Etiketterare: Execute", t_fix)
        fyl = when(evs, "Fyllare+Kapsylerare: Unsuspending", t_fix)
        res.append(("S3: fyllaren startar sist (efter etiketteraren)", eti is not None and fyl is not None and eti < fyl, f"ET {eti}, FYL {fyl}"))
        if eti is not None and fyl is not None:
            res.append(("S3: fyllarens väntan 150 s ±10 % (kalibrerad)", abs((fyl - eti) - 150) <= 15, f"{fyl - eti:g} s"))
        return res
    stop = [when(evs, f"{n}: Suspended / Tailback", FAULT_START) for n in ("Packare", "Etiketterare", "Fyllare+Kapsylerare")]
    res.append(("S3: stopp sprids packare → etiketterare → fyllare", None not in stop and stop == sorted(stop) and len(set(stop)) == 3, str(stop)))
    for n in ("Packare", "Etiketterare"):
        seq = [when(evs, f"{n}: hastighet MEDIUM"), when(evs, f"{n}: hastighet SLOW"), when(evs, f"{n}: Suspended / Tailback", FAULT_START)]
        res.append((f"S3: {n} medel → långsam → stopp", None not in seq and seq[0] < seq[1] < seq[2], str(seq)))
    pal = when(evs, "Palletiserare: Execute", t_fix)
    pak_s, pak = when(evs, "Packare: Unsuspending", t_fix), when(evs, "Packare: Execute", t_fix)
    eti_s, eti = when(evs, "Etiketterare: Unsuspending", t_fix), when(evs, "Etiketterare: Execute", t_fix)
    fyl_s, fyl = when(evs, "Fyllare+Kapsylerare: Unsuspending", t_fix), when(evs, "Fyllare+Kapsylerare: Execute", t_fix)
    ok = None not in (pal, pak_s, pak, eti_s, eti, fyl_s, fyl)
    res.append(("S3: omstart bakifrån pall → pack → ET → fyllare", ok and pal < pak < eti < fyl, f"{pal} {pak} {eti} {fyl}"))
    if ok:
        for name, got, want in (("22 s", pak_s - pal, 22), ("40 s", eti_s - pak, 40), ("150 s", fyl_s - eti, 150), ("212 s totalt", fyl - t_fix, 212)):
            res.append((f"S3: väntan {name} ±10 %", abs(got - want) <= S3_REL * want, f"{got:g} s"))
    return res


def compare(which, ref_path, plc_path, strict):
    mode = 0 if strict else 1
    tol = {k: v[mode] for k, v in TOL.items()}
    h_ref, ref = load(ref_path)
    h_plc, plc = load(plc_path)
    res = [("K0 väggen: inga DONT_READ i loggen", not any("DONT_READ" in c for c in h_plc) and
            not any("DONT_READ" in v for row in plc for v in row.values()), "")]
    res.append(("K1 kolumner identiska", h_ref == h_plc, f"{len(h_plc)} kolumner"))
    t_ok = [r["t_s"] for r in ref] == [str(int(float(r["t_s"]))) for r in plc]
    res.append(("K2 samma steg (t_s 0..slut)", t_ok, f"{len(ref)} mot {len(plc)} rader"))
    e_ref, e_plc = events(ref), events(plc)
    seq_ok = [(m, x) for _, m, x in e_ref] == [(m, x) for _, m, x in e_plc]
    res.append(("K3 samma händelser i samma ordning", seq_ok, f"{len(e_ref)} mot {len(e_plc)} händelser"))
    if seq_ok:
        dt = max((abs(a[0] - b[0]) for a, b in zip(e_ref, e_plc)), default=0)
        res.append((f"K4 händelsetider inom {tol['event_s']} s", dt <= tol["event_s"], f"max avvikelse {dt:g} s"))
    if t_ok:
        db = max(abs(float(a[c]) - float(b[c])) for a, b in zip(ref, plc) for c in ("b1", "b2", "b3"))
        res.append((f"K5 buffertnivåer inom {tol['level']:.2f} flaskor", db <= tol["level"], f"max avvikelse {db:.4f}"))
        if tol["flow"] is not None:
            df = max(abs(float(a[f"{m}_flow"]) - float(b[f"{m}_flow"])) for a, b in zip(ref, plc) for m in MACHINES)
            res.append((f"K6 flöden inom {tol['flow']} fl/s", df <= tol["flow"], f"max avvikelse {df:.6f}"))
        o_ref, o_plc = float(ref[-1]["out"]), float(plc[-1]["out"])
        if tol["out_abs"] is not None:
            res.append((f"K7 producerat inom {tol['out_abs']} flaskor", abs(o_ref - o_plc) <= tol["out_abs"], f"{o_ref} mot {o_plc:.3f}"))
        else:
            res.append((f"K7 producerat inom {tol['out_rel']:.0%}", abs(o_ref - o_plc) <= tol["out_rel"] * o_ref, f"{o_ref} mot {o_plc:.1f}"))
    res += [("K8 " + n, ok, d) for n, ok, d in s3_checks(which, e_plc)]
    return res


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    result = compare(args[0], args[1], args[2], "--strict" in sys.argv)
    for name, ok, detail in result:
        print(f"{'OK  ' if ok else 'FEL '} {name}  [{detail}]")
    bad = sum(not ok for _, ok, _ in result)
    print(f"RESULTAT: {len(result) - bad}/{len(result)} OK ({'strikt' if '--strict' in sys.argv else 'PLC-tolerans'})")
    sys.exit(1 if bad else 0)
