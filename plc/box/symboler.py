"""Every symbol the PLC code takes from outside plc/st, with library, qualification rule and source.

`check()` is a closed-world test of plc/st: a name must be declared in plc/st, be a language word, or be in SYMBOLS.
A library symbol must come from a library the build script adds (fjl2_common.LIBRARIES) and must be written the way
that library's qualified_only flag requires. Run: python3 symboler.py [--st DIR] (--st = another folder, e.g. an old package, to show the check failing on it);
python3 symboler.py --markdown writes SYMBOLER.md. SysFile/SysTypes are not in the table: ANTECKNING_SYSFILE.md.
"""
import re
import sys
from collections import namedtuple
from pathlib import Path

from iec_namn import declared_identifiers, strip_noise

PLC = Path(__file__).resolve().parents[1]
DOC = "https://content.helpme-codesys.com/en/"
SRC = {
    "TON": DOC + "libs/Standard/Current/Timer/TON.html",
    "R_TRIG": DOC + "libs/Standard/Current/Trigger/R_TRIG.html",
    "CONCAT": DOC + "libs/Standard/Current/String-Functions/CONCAT.html",
    "MIN": DOC + "CODESYS%20Development%20System/_cds_operator_min.html",
    "CONV_REAL": DOC + "CODESYS%20Development%20System/_cds_operator_real_to.html",
    "CONV_INT": DOC + "CODESYS%20Development%20System/_cds_operator_convert_integer.html",
    "ScriptLibManObject": DOC + "ScriptingEngine/ScriptLibManObject.html",
    "KEYWORDS": DOC + "CODESYS%20Development%20System/_cds_keywords.html",
}
QUALIFIED_RULE = SRC["ScriptLibManObject"] + " (ScriptLibraryReference.qualified_only, default True)"

Sym = namedtuple("Sym", "name kind library members source note")
# library None = built into the language, no library reference needed.
SYMBOLS = [
    Sym("TON", "function block", "Standard", ("IN", "PT", "Q", "ET"), SRC["TON"], "official example: TONInst : TON"),
    Sym("R_TRIG", "function block", "Standard", ("CLK", "Q"), SRC["R_TRIG"], "official example: RTRIGInst : R_TRIG"),
    Sym("CONCAT", "function", "Standard", (), SRC["CONCAT"],
        "returns STRING(255); a longer result is silently truncated (PRG_Log builds each line in 3 segments)"),
    Sym("MIN", "operator", None, (), SRC["MIN"], "MIN(IN0, IN1, ...), all data types"),
    Sym("DINT_TO_STRING", "conversion operator", None, (), SRC["CONV_INT"], "STRING target: declare it long enough"),
    Sym("DINT_TO_LREAL", "conversion operator", None, (), SRC["CONV_INT"], ""),
    Sym("LREAL_TO_STRING", "conversion operator", None, (), SRC["CONV_REAL"],
        "mantissa limited to 6 decimal places, rounded; text layout UNKNOWN"),
]
NAMESPACE = {"Standard": "Standard"}  # ns= in bygglogg_steg2_20261207_132701. Only what is used; SysFile/SysTypes: ANTECKNING_SYSFILE.md

LANGUAGE_WORDS = set("""
AND ARRAY BOOL CASE CONSTANT DINT DO ELSE ELSIF END_CASE END_FOR END_FUNCTION END_FUNCTION_BLOCK END_IF END_PROGRAM
END_STRUCT END_TYPE END_VAR FALSE FOR FUNCTION FUNCTION_BLOCK IF INT LREAL NOT OF OR PROGRAM RETURN STRING STRUCT THEN
TIME TO TRUE TYPE VAR VAR_GLOBAL VAR_INPUT VAR_OUTPUT
""".split())   # keywords page (SRC["KEYWORDS"]); ELSIF from the IEC IF syntax

_PRAGMA = re.compile(r"\{[^}]*\}")
_LITERAL = re.compile(r"\b[A-Za-z]*#[\w.]+|\b\d[\w.]*")
_TOKEN = re.compile(r"(?<![\w.])([A-Za-z_]\w*)")


def _code(text):
    return _LITERAL.sub(" ", _PRAGMA.sub(" ", strip_noise(text)))


def check(texts, libs, symbols=None, namespace=None):
    """texts: {file name: ST text}; libs: {library title: qualified_only} as the build script leaves them.
    symbols/namespace default to the table above; tests pass extra ones to prove the prefix rule.
    Returns a list of problems; [] = ok."""
    symbols = SYMBOLS if symbols is None else symbols
    namespace = NAMESPACE if namespace is None else namespace
    by_name = {s.name: s for s in symbols}
    members = {m for s in symbols for m in s.members}
    declared = {n for t in texts.values() for n, _, _ in declared_identifiers(t)}
    declared |= {Path(f).stem for f in texts}   # a GVL is named after its file, as in the CODESYS project
    problems = []
    for fname, text in sorted(texts.items()):
        code = _code(text)
        for m in re.finditer(r"[A-Za-z_]\w*", code):
            name, pre = m.group(), code[:m.start()].rstrip()
            qualifier = re.search(r"([A-Za-z_]\w*)\s*\.$", pre)
            if name in members and (qualifier or code[m.end():].lstrip().startswith(":=")):
                continue   # FB member `inst.Q` or call parameter `IN := ...`
            if name in declared or name in LANGUAGE_WORDS:
                continue
            if name in namespace.values() and code[m.end():].lstrip().startswith("."):
                continue   # library namespace as prefix; the symbol after it is checked on its own
            sym = by_name.get(name)
            if sym is None:
                if not qualifier:  # `a.b`: b is a member of something declared; a is checked on its own
                    problems.append("%s: okand symbol %s" % (fname, name))
                continue
            if sym.library is None:
                continue
            if sym.library not in libs:
                problems.append("%s: %s kommer fran %s, som inte laggs till" % (fname, name, sym.library))
            elif libs[sym.library] and not (qualifier and qualifier.group(1) == namespace[sym.library]):
                problems.append("%s: %s kraver prefix %s. (qualified_only=True)" % (fname, name, namespace[sym.library]))
            elif not libs[sym.library] and qualifier:
                problems.append("%s: %s ska skrivas utan prefix (qualified_only=False)" % (fname, name))
    return sorted(set(problems))


def current_libs():
    sys.path.insert(0, str(PLC / "codesys"))
    import fjl2_common as c
    return {t: t not in c.UNQUALIFIED_LIBRARIES for t in c.LIBRARIES}


def markdown():
    libs = current_libs()
    out = ["# Symboler fran bibliotek och sprak (genereras av plc/box/symboler.py, ror inte for hand)", "",
           "Regel for prefix: " + QUALIFIED_RULE + ".",
           "Observerat (bygglogg_steg2_20261207_132701.txt rad 36): #Standard ns=Standard qualified_only=False, och steg2c byggde utan Standard-fel.",
           "Byggskriptet laggar till: " + ", ".join("%s (%s)" % (t, "prefix kravs" if q else "utan prefix") for t, q in libs.items()) + ".",
           "", "| Symbol | Slag | Bibliotek | Namnrum | Skrivs i koden | Kalla | Anmarkning |", "|---|---|---|---|---|---|---|"]
    for s in SYMBOLS:
        if s.library is None:
            lib, ns, form = "inget (sprak)", "-", s.name
        else:
            lib, ns = s.library, NAMESPACE[s.library]
            form = (ns + "." + s.name) if libs.get(s.library, True) else s.name
        out.append("| %s | %s | %s | %s | `%s` | %s | %s |" % (s.name, s.kind, lib, ns, form, s.source, s.note))
    out += ["", "Medlemmar: " + "; ".join("%s: %s" % (s.name, ", ".join(s.members)) for s in SYMBOLS if s.members) + ".", "",
            "Sprakord (sluten lista, kalla: " + SRC["KEYWORDS"] + "): " + " ".join(sorted(LANGUAGE_WORDS)) + ".", ""]
    return "\n".join(out)


def main(argv):
    if "--markdown" in argv:
        (PLC / "SYMBOLER.md").write_text(markdown())
        return 0
    st = Path(argv[argv.index("--st") + 1]) if "--st" in argv else PLC / "st"
    libs = current_libs()
    problems = check({p.name: p.read_text() for p in sorted(st.glob("*.st"))}, libs)
    print("SYMBOLER|%s|%s|bibliotek=%s|problem=%d" % ("OK" if not problems else "FEL", st, libs, len(problems)))
    for p in problems:
        print("  " + p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
