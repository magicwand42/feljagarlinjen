# encoding:utf-8
"""Shared helpers for the step 2 CODESYS scripts (IronPython 2.7 compatible, no CODESYS calls at import).

Folder layout on Anton's PC (copied from the box):
  C:\\Users\\USER\\Documents\\Feljagarlinjen\\plc\\codesys\\   these scripts
  C:\\Users\\USER\\Documents\\Feljagarlinjen\\plc\\st\\        ST sources
  C:\\Users\\USER\\Documents\\Feljagarlinjen\\plc\\bevis\\     logs and CSV written by the scripts
"""
from __future__ import print_function

import datetime
import os
import re
import sys
import traceback

DEFAULT_PROJECT = r"C:\Users\USER\Documents\CODESYS\Feljagarlinjen.project"
FORBIDDEN_NAMES = ()  # filenames this script must never open
DEFAULT_APP_NAME = "Application"   # what proj.add creates (confirmed on Anton's PC 2026-12-07, bygglogg_steg2_20261207_130511)
OWN_APP_NAME = "FeljagarApp"       # unused: rename under --noUI is disabled (see fjl2_byt_appnamn.py)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PLC_DIR = os.path.dirname(SCRIPT_DIR)
ST_DIR = os.path.join(PLC_DIR, "st")
BEVIS_DIR = os.path.join(PLC_DIR, "bevis")

# Libraries the build script adds. Every external symbol used in plc/st must come from one of these (plc/box/symboler.py).
# Standard: placeholder, official TON/R_TRIG examples are unqualified, so its qualified_only is set to False.
# A library listed here but not in UNQUALIFIED_LIBRARIES keeps the API default qualified_only=True
# (ScriptLibManObject.html: "the name of the library is mandatory for any access to the library content").
LIBRARIES = ["Standard"]
UNQUALIFIED_LIBRARIES = ["Standard"]

# creation order: types, globals, functions, function blocks, programs
KIND_ORDER = ("enum", "struct", "gvl", "function", "function_block", "program")

_state = {"path": None}


class ScriptFailure(Exception):
    pass


def init_log(prefix):
    """Create the log file now; every log() line is appended at once, so a crash or hang still leaves evidence."""
    if not os.path.isdir(BEVIS_DIR):
        os.makedirs(BEVIS_DIR)
    _state["path"] = os.path.join(BEVIS_DIR, "%s_%s.txt" % (prefix, datetime.datetime.now().strftime("%Y%m%d_%H%M%S")))
    with open(_state["path"], "w") as f:
        f.write("")
    print("LOGGFIL|" + _state["path"])
    return _state["path"]


def log(tag, *parts):
    line = "|".join([tag] + [str(p) for p in parts])
    print(line)
    if _state["path"]:
        with open(_state["path"], "a") as f:
            f.write(line + "\n")


class step(object):
    """`with step("name"):` logs STEG|name|START, then OK, or FEL|type|message plus the last frames, and re-raises."""

    def __init__(self, name):
        self.name = name

    def __enter__(self):
        log("STEG", self.name, "START")
        return self

    def __exit__(self, etype, evalue, tb):
        if etype is None:
            log("STEG", self.name, "OK")
            return False
        log("STEG", self.name, "FEL", etype.__name__, evalue)
        try:
            for fname, line, func, _ in traceback.extract_tb(tb)[-4:]:
                log("RAD", self.name, os.path.basename(fname), line, func)
        except Exception:  # frame info is a bonus; never hide the real error
            pass
        return False


def quiet_prompts(system, scope):
    """Documented way to keep noUI scripts from waiting on dialogs (ScriptSystem.html).

    script_prompt_handling = LogPrompts (1): "Logs handled prompts" (message, result, options).
    log_prompt_details = True: logs message keys as JSON, for System.prompt_answers if we ever need them.
    SuppressPrompts (0) is "none of the flags"; it "silently suppressed using their default selction and result.
    If no default selection can be applied, an exception is thrown." LogPrompts is a flag on top of that
    handling: a prompt without a default still throws (seen: app.rename, bytnamnlogg_steg2_20261207_140529).
    scope = the script's globals(). Not fatal if the property is missing: it is only a safeguard.
    """
    with step("prompts_tysta"):
        try:
            handling = scope.get("ScriptPromptHandling")
            system.script_prompt_handling = handling.LogPrompts if handling else 1
            system.log_prompt_details = True
        except Exception as e:
            log("PROMPTS", "kunde inte sattas", type(e).__name__, e)


def dump_messages(system):
    """Copy CODESYS' own message store (incl. prompt details) into our log after a failure.

    ScriptSystem.html: get_message_categories(bActive=True) returns only categories that have had a message
    in this CODESYS instance; False returns every category in the installation. The rename-failure log
    (bytnamnlogg_steg2_20261207_140529) got `Value cannot be null. Parameter name: category` from the old
    call with False, so no prompt details were saved. We now ask for active categories only, skip a bad
    category, and fall back to get_messages() (default ScriptMessage category).
    """
    n = 0
    cats = []
    try:
        cats = list(system.get_message_categories(True))
    except Exception as e:
        log("MELDING", "kategorier_kunde_inte_lasas", type(e).__name__, e)
    for cat in cats:
        if cat is None:
            continue
        try:
            desc = system.get_message_category_description(cat)
        except Exception:
            desc = str(cat)
        try:
            msgs = system.get_message_objects(cat)
        except Exception as e:
            log("MELDING", desc, "kunde_inte_lasas", type(e).__name__, e)
            continue
        for m in msgs:
            try:
                log("MELDING", desc, getattr(m, "severity", ""), getattr(m, "text", m))
            except Exception as e:
                log("MELDING", desc, type(e).__name__, e)
            n += 1
            if n >= 60:
                return
    if n == 0:
        try:
            for text in system.get_messages():
                log("MELDING", "ScriptMessage", text)
                n += 1
                if n >= 60:
                    return
        except Exception as e:
            log("MELDING", "get_messages_kunde_inte_lasas", type(e).__name__, e)


def project_path(argv):
    """Project path from --scriptargs (argv[1]) or the default. Refuses any filename in FORBIDDEN_NAMES."""
    path = argv[1] if len(argv) > 1 and argv[1] else DEFAULT_PROJECT
    path = os.path.abspath(path)
    name = path.replace("\\", "/").split("/")[-1].lower()
    if name in FORBIDDEN_NAMES:
        raise ScriptFailure("Vagrar rora %s" % path)
    if not name.endswith(".project"):
        raise ScriptFailure("Projektsokvagen maste sluta pa .project: %s" % path)
    return path


def kind_of(name):
    for prefix, kind in (("E_", "enum"), ("ST_", "struct"), ("GVL_", "gvl"), ("FB_", "function_block"),
                         ("F_", "function"), ("PRG_", "program"), ("PLC_PRG", "program")):
        if name.startswith(prefix):
            return kind
    raise ScriptFailure("Okant objektnamn (prefix): %s" % name)


def st_objects(st_dir=ST_DIR):
    """[(name, kind, text)] for every .st file, in creation order."""
    names = sorted(f[:-3] for f in os.listdir(st_dir) if f.endswith(".st"))
    objs = []
    for n in names:
        with open(os.path.join(st_dir, n + ".st")) as f:
            objs.append((n, kind_of(n), f.read()))
    return sorted(objs, key=lambda o: (KIND_ORDER.index(o[1]), o[0]))


def split_st(text):
    """(declaration, implementation or None), split at the line '// IMPLEMENTATION'.

    The trailing END_PROGRAM / END_FUNCTION_BLOCK / END_FUNCTION line is dropped: the CODESYS editor has none.
    """
    marker = "// IMPLEMENTATION"
    if marker not in text:
        return text.strip() + "\n", None
    decl, impl = text.split(marker, 1)
    lines = impl.strip().splitlines()
    if lines and lines[-1].strip() in ("END_PROGRAM", "END_FUNCTION_BLOCK", "END_FUNCTION"):
        lines = lines[:-1]
    return decl.strip() + "\n", "\n".join(lines).strip() + "\n"


def function_return_type(decl):
    m = re.search(r"^\s*FUNCTION\s+\w+\s*:\s*([^\r\n]+?)\s*$", decl, re.M)
    if not m:
        raise ScriptFailure("Hittar ingen returtyp i FUNCTION-deklarationen")
    return m.group(1)


def find_application(proj):
    apps = [o for o in proj.get_children(True) if o.is_application]
    if len(apps) != 1:
        raise ScriptFailure("Vantade 1 Application i projektet, hittade %d" % len(apps))
    return apps[0]


def open_project(projects, path):
    """Open an existing project (never creates). projects = the injected scriptengine object."""
    if not os.path.exists(path):
        raise ScriptFailure("Projektet finns inte, kor fjl2_bygg_projekt.py forst: %s" % path)
    if projects.primary:
        projects.primary.close()
    return projects.open(path)


def library_already_present(title, names):
    """True iff `title` is already in the library manager.

    `names` are ScriptLibraryReference.name values (ScriptLibManObject.html):
    placeholders are "#Name", managed libraries are "Name, Version (Company)".
    Must not use a substring match: the first successful PC build logged
    BIBLIOTEK_FINNS|#IoStandard|... and then skipped Standard because "Standard"
    is a substring of "#IoStandard" (bygglogg_steg2_20261207_131459).
    """
    for n in names:
        if n == "#" + title:
            return True
        if n == title or n.startswith(title + ", "):
            return True
    return False


def is_unqualified_ref(name, placeholder_name=None):
    """True iff a library reference is one whose qualified_only we relax (UNQUALIFIED_LIBRARIES)."""
    return any(library_already_present(t, [name]) or placeholder_name == t for t in UNQUALIFIED_LIBRARIES)
