"""Build the package for Anton's PC and its SHA256.

  python3 packa.py           -> plc/paket/feljagarlinjen_plc_steg2d.zip (st/*.st + codesys/*.py), full package
  python3 packa.py steg2e    -> plc/paket/feljagarlinjen_plc_steg2e.zip (only the changed codesys scripts)
"""
import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLC = ROOT / "plc"
PAKET = PLC / "paket"

STEG2E_FILES = (
    "plc/codesys/fjl2_kor_scenarier.py",
    "plc/codesys/fjl2_common.py",
    "plc/codesys/fjl2_byt_appnamn.py",
)


def write_zip(out, files):
    PAKET.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.relative_to(ROOT))
    digest = hashlib.sha256(out.read_bytes()).hexdigest().upper()
    (PAKET / (out.stem + ".SHA256.txt")).write_text("%s  %s\n" % (digest, out.name))
    # keep SHA256.txt pointing at the zip we just built (and leave steg2d's sidecar alone when packing steg2e)
    if out.name.endswith("steg2d.zip"):
        (PAKET / "SHA256.txt").write_text("%s  %s\n" % (digest, out.name))
    print("%s (%d filer) SHA256 %s" % (out, len(files), digest))
    return digest


def main(argv):
    if argv[1:] == ["steg2e"]:
        files = [ROOT / rel for rel in STEG2E_FILES]
        missing = [f for f in files if not f.exists()]
        if missing:
            raise SystemExit("saknas: %s" % missing)
        return write_zip(PAKET / "feljagarlinjen_plc_steg2e.zip", files)
    files = sorted((PLC / "st").glob("*.st")) + sorted((PLC / "codesys").glob("*.py"))
    return write_zip(PAKET / "feljagarlinjen_plc_steg2d.zip", files)


if __name__ == "__main__":
    main(sys.argv)
