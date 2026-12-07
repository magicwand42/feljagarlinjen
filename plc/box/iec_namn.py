"""Reserved IEC/CODESYS identifiers and library type names, with sources.

Used by the ST interpreter and by plc/tests/test_identifikatorer.py so a reserved
name or an undocumented Library.Type is caught on the box, not on Anton's PC.
"""
import re

# Official: "Keywords cannot be used as variable names."
# https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_keywords.html
# Official: "An identifier is not permitted to be identical to a keyword."
# https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_rules.html
#
# The official keywords page lists examples (VAR, END_VAR, BOOL_TO_INT, IF, THEN, ELSE,
# LTIME, MUL, XOR, PERSISTENT, PROGRAM) and a few extra (ACTION, END_ACTION, END_FUNCTION,
# END_FUNCTION_BLOCK, END_PROGRAM, VAR_ACCESS, READ_ONLY, READ_WRITE, PARAMS) but is not a
# complete table. DT is called a keyword on the official date/time page:
# https://content.helpme-codesys.com/en/CODESYS%20Development%20System/_cds_operands_constant_date.html
#   "Use the DATE_AND_TIME keyword (DT) to specify a date and time."
#   Grammar: DATE_AND_TIME | date_and_time | DT | dt
# (same page: TIME_OF_DAY / TOD, LDATE_AND_TIME / LDT, LTIME_OF_DAY / LTOD).
#
# Complete reserved-keyword table, same wording ("cannot be used as identifiers for
# variables or POUs"), from the CODESYS help republished by ABB:
# https://help.plc.abb.com/keywords_in_codesys.html
# That table includes DT ("Time data types"), TIME, TOD, DATE, and the IL words S and R.
# It uses ELSEIF (CODESYS/IEC also have ELSIF). ELSIF is added from IEC 61131-3 / CODESYS
# IF syntax, not from that table.
#
# Conversion operators are keywords too (official keywords page: BOOL_TO_INT; ABB page:
# "Additionally all conversion operators ... are handled as keywords."). Only the
# conversions that our ST actually uses are listed by name; a name like FOO_TO_BAR
# is also rejected by looks_like_conversion().

RESERVED = set("""
ABS ACOS ACTION ADD ADR ADRINST AND ANDN ARRAY ASIN AT ATAN
BITADR BOOL BY BYTE
CAL CALC CALCN CASE CONSTANT COS
DATE DATE_AND_TIME DINT DIV DO DT DWORD
ELSE ELSEIF ELSIF END_ACTION END_CASE END_FOR END_FUNCTION END_FUNCTION_BLOCK
END_IF END_PROGRAM END_REPEAT END_STRUCT END_TYPE END_VAR END_WHILE
EQ EXIT EXP EXPT
FALSE FOR FUNCTION FUNCTION_BLOCK
GE GT
IF INDEXOF INI INT
JMP JMPC JMPCN
LD LDN LDATE LDATE_AND_TIME LDT LE LINT LN LOG LREAL LTIME LTIME_OF_DAY LTOD LT LWORD
MAX MIN MOD MOVE MUL MUX
NE NOT
OF OR ORN
PARAMS PERSISTENT POINTER PROGRAM
R READ_ONLY READ_WRITE REAL REPEAT RET RETAIN RETC RETCN RETURN ROL ROR
S SEL SHL SHR SIN SINT SIZEOF SQRT ST STN STRING STRUCT SUB
TAN THEN TIME TIME_OF_DAY TO TOD TRUE TRUNC TYPE
UDINT UINT ULINT UNTIL USINT
VAR VAR_ACCESS VAR_CONFIG VAR_CONSTANT VAR_EXTERNAL VAR_GLOBAL VAR_IN_OUT VAR_INPUT VAR_OUTPUT
WHILE WORD WSTRING
XOR XORN
BOOL_TO_INT DINT_TO_LREAL DINT_TO_STRING LREAL_TO_STRING
""".split())

# Official Standard library (Placeholder: Standard):
# https://content.helpme-codesys.com/en/libs/Standard/Current/index.html
# Types/FBs and functions. Official examples declare them unqualified:
#   RTRIGInst : R_TRIG ;   https://content.helpme-codesys.com/en/libs/Standard/Current/Trigger/R_TRIG.html
#   TONInst : TON ;        https://content.helpme-codesys.com/en/libs/Standard/Current/Timer/TON.html
STANDARD_TYPES = {
    "RS", "SR", "CTD", "CTU", "CTUD", "RTC",
    "TOF", "TON", "TP", "F_TRIG", "R_TRIG",
}
STANDARD_FUNCS = {
    "CONCAT", "DELETE", "FIND", "INSERT", "LEFT", "LEN", "MID", "REPLACE", "RIGHT",
}

# External library symbols and their qualification rule: plc/box/symboler.py (the first PC compile's guess that
# SysFile names work unqualified was wrong: bygglogg_steg2_20261207_132701).

# Qualified type names (Namespace.Type) allowed in declarations. Empty on purpose:
# none of the libraries we add document a required prefix in their official examples,
# and Standard.R_TRIG was exactly the form the compiler rejected when the library was
# missing (bygglogg_steg2_20261207_131459). If a later official page requires a prefix,
# add that name here with a link.
ALLOWED_QUALIFIED_TYPES = set()

_DECL = re.compile(
    r"(?m)^\s*(?:[A-Za-z_][\w]*\s*,\s*)*([A-Za-z_][\w]*)\s*:\s*"
    r"([A-Za-z_][\w]*(?:\.[A-Za-z_][\w]*)?)"
)
_POU = re.compile(
    r"(?im)^\s*(?:TYPE|FUNCTION_BLOCK|FUNCTION|PROGRAM|METHOD|INTERFACE)\s+([A-Za-z_][\w]*)"
)
_ENUM = re.compile(r"(?m)^\s*([A-Za-z_][\w]*)\s*(?:=\s*[^,\n]+)?\s*,?\s*$")
_COMMENT = re.compile(r"\(\*.*?\*\)|//[^\n]*", re.S)
_STRING = re.compile(r"'(?:\$'|[^'])*'")
_CONV = re.compile(r"^[A-Z][A-Z0-9_]*_TO_[A-Z][A-Z0-9_]*$")


def strip_noise(text):
    return _STRING.sub("''", _COMMENT.sub(" ", text))


def looks_like_conversion(name):
    return bool(_CONV.match(name.upper()))


def is_reserved(name):
    u = name.upper()
    return u in RESERVED or looks_like_conversion(u)


def declared_identifiers(text):
    """Names we introduce: POU/type names, declared variables/fields, enum members."""
    body = strip_noise(text)
    names = []
    for m in _POU.finditer(body):
        names.append((m.group(1), "pou", m.start()))
    for m in _DECL.finditer(body):
        names.append((m.group(1), "var", m.start()))
    # enum members: inside a TYPE ... ( ... ) that is not a struct
    for m in re.finditer(r"(?is)TYPE\s+\w+\s*:\s*\((.*?)\)", body):
        for em in _ENUM.finditer(m.group(1)):
            names.append((em.group(1), "enum", m.start() + em.start()))
    return names


def reserved_identifiers(text):
    return [(n, kind) for n, kind, _ in declared_identifiers(text) if is_reserved(n)]


def declared_qualified_types(text):
    """Type names of the form X.Y in a declaration (`name : X.Y`)."""
    body = strip_noise(text)
    return [m.group(2) for m in _DECL.finditer(body) if "." in m.group(2)]


def illegal_qualified_types(text):
    return [t for t in declared_qualified_types(text) if t not in ALLOWED_QUALIFIED_TYPES]
