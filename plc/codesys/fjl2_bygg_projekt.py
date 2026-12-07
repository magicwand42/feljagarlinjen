# encoding:utf-8
"""Step 2a: create the NEW project Feljagarlinjen.project, import plc/st/*.st, add libraries and task, build.

Run on Anton's PC (one line):
  CODESYS.exe --profile="CODESYS V3.5 SP22 Patch 5" --runscript="...\\plc\\codesys\\fjl2_bygg_projekt.py" --noUI
Optional project path: --scriptargs:"C:\\...\\Other.project"

Fails loudly (exit code 2) and changes nothing if the project file already exists. Never overwrites an existing project file.
Keeps the default application name ("Application", confirmed by the first PC run). There is no rename:
app.rename under --noUI failed twice (bytnamnlogg_steg2_20261207_140529). See KOMMANDON.md.
Every API call is wrapped in `step(...)`: log lines STEG|name|START and OK or FEL|exception type|message|RAD lines.
Exit code: 0 = built without errors, 1 = build errors, 2 = stopped before build.

API sources (CODESYS Scripting API, https://content.helpme-codesys.com/en/ScriptingEngine/):
  projects.primary/.close/.create          ScriptProjects.html, ScriptProject.html (close, save)
  device_repository.get_all_devices         ScriptDeviceRepository.html
  proj.add(name, type, id, version)         ScriptDeviceObject.html (add)
  obj.get_children/.find, is_application    ScriptTreeObject.html, ScriptApplication.html (ScriptApplicationMarker)
  obj.get_name()                            ScriptObject.html
  app.get_library_manager (Projects and Application objects have it)   ScriptLibManObject.html (ScriptLibManObjectContainer)
  system.script_prompt_handling, log_prompt_details, ScriptPromptHandling.LogPrompts   ScriptSystem.html
  app.get_library_manager, libman.get_libraries/.add_library, ManagedLib.title/.version
                                            ScriptLibManObject.html
  device_repository: worked on Anton's PC (ENHET line in the first build log). librarymanager (LibManager injected
  "under the name library manager"): ScriptLibManObject.html; not yet reached on the PC.
  create_dut/create_gvl/create_function/create_function_block/create_program, DutType
                                            ScriptIecLanguageObjectContainer.html
  textual_declaration/textual_implementation .replace(text)   ScriptTextualObject.html
  app.create_task_configuration, tc.create_task, KindOfTask, interval, interval_unit, pous.add
                                            ScriptApplication.html, ScriptTaskConfigObject.html
  app.build, system.get_message_categories/get_message_objects, Severity, system.exit
                                            ScriptApplication.html, ScriptSystem.html
Command line (--profile, --runscript, --scriptargs, --noUI): CODESYS Scripting/_cds_starting_script_via_command_line.html
"""
from __future__ import print_function

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
from fjl2_common import (LIBRARIES, ScriptFailure, dump_messages, find_application, function_return_type, init_log,  # noqa: E402
                         is_unqualified_ref, library_already_present, log, project_path, quiet_prompts, split_st, st_objects, step)
from scriptengine import *  # noqa: F401,F403,E402

DEVICE_NAME = "CODESYS Control Win V3 x64"
TASK_NAME = "MainTask"
TASK_MS = "1000"   # one cycle = one simulated step T_STEP = 1 s (DESIGNVAL, same as demo/sim.py)


def version_key(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit())


def pick_device():
    devs = [d for d in device_repository.get_all_devices(name=DEVICE_NAME, source=None)
            if d.device_info.name == DEVICE_NAME]
    if not devs:
        raise ScriptFailure("Hittar ingen enhet '%s' i device repository" % DEVICE_NAME)
    dev = max(devs, key=lambda d: version_key(d.device_id.version))
    log("ENHET", dev.device_info.name, dev.device_id.type, dev.device_id.id, dev.device_id.version)
    return dev


def add_library(libman, present, title):
    if library_already_present(title, present):
        log("BIBLIOTEK_FINNS_REDAN", title)
        return
    cands = [lib for lib in librarymanager.get_all_libraries() if lib.title == title]
    if not cands:
        raise ScriptFailure("Biblioteket '%s' ar inte installerat" % title)
    lib = max(cands, key=lambda lib: version_key(lib.version))
    # Official Standard library docs: Placeholder: Standard. A placeholder gets the name "#Standard"
    # (ScriptLibManObject.html) and the namespace Standard, so the library is actually present.
    if title == "Standard":
        libman.add_placeholder(title, lib)
        log("BIBLIOTEK_TILLAGT", "platshallare", title, lib.displayname, lib.default_namespace)
    else:
        libman.add_library(lib)
        log("BIBLIOTEK_TILLAGT", lib.displayname, lib.default_namespace)


def log_library_refs(libman):
    """Log each reference (placeholder or fixed, namespace, qualified_only) and relax the UNQUALIFIED_LIBRARIES.

    Official TON/R_TRIG examples are unqualified. ScriptLibManObject.html: qualified_only
    defaults to True, which would require the namespace as a prefix. We set it to False
    on the Standard reference so the documented names compile. Nothing else is added.
    """
    try:
        refs = list(libman.references)
    except Exception as e:
        log("BIBLIOTEK_REF", "kunde inte lasas", type(e).__name__, e)
        return
    for ref in refs:
        ns = getattr(ref, "namespace", None)
        qo = getattr(ref, "qualified_only", None)
        ph = getattr(ref, "is_placeholder", None)
        log("BIBLIOTEK_REF", ref.name, "platshallare=%s" % ph, "ns=%s" % ns, "qualified_only=%s" % qo)
        if is_unqualified_ref(str(ref.name), getattr(ref, "placeholder_name", None)) and qo is not False:
            try:
                ref.qualified_only = False
                log("BIBLIOTEK_REF", ref.name, "qualified_only=False_satt")
            except Exception as e:
                log("BIBLIOTEK_REF", ref.name, "qualified_only_kunde_inte_sattas", type(e).__name__, e)


def create_object(app, name, kind, text):
    decl, impl = split_st(text)
    if kind == "enum":
        obj = app.create_dut(name, DutType.Enumeration)
    elif kind == "struct":
        obj = app.create_dut(name, DutType.Structure)
    elif kind == "gvl":
        obj = app.create_gvl(name)
    elif kind == "function":
        obj = app.create_function(name, function_return_type(decl))
    elif kind == "function_block":
        obj = app.create_function_block(name)
    else:
        obj = app.create_program(name)
    obj.textual_declaration.replace(decl)
    if impl is not None:
        obj.textual_implementation.replace(impl)
    log("OBJEKT", "SKAPAT", kind, name)


def add_task(app):
    tcs = [c for c in app.get_children(False) if c.is_task_configuration]
    tc = tcs[0] if tcs else app.create_task_configuration()
    tasks = [c for c in tc.get_children(False) if c.is_task]
    if tasks:
        raise ScriptFailure("Ovantat: enheten har redan en task (%s)" % tasks[0].get_name(False))
    task = tc.create_task(TASK_NAME)
    task.kind_of_task = KindOfTask.Cyclic
    task.interval = TASK_MS
    task.interval_unit = "ms"
    task.pous.add("PLC_PRG")
    log("TASK", TASK_NAME, "cyklisk", TASK_MS + " ms", "PLC_PRG")


def build_errors():
    errors = 0
    for cat in system.get_message_categories(True):
        desc = system.get_message_category_description(cat)
        for m in system.get_message_objects(cat):
            log("MEDDELANDE", desc, m.severity, m.text)
            if m.severity in (Severity.FatalError, Severity.Error):
                errors += 1
    return errors


def build_project():
    """All steps in order. Returns (application, error count). An exception stops everything (never retried)."""
    with step("sokvag"):
        path = project_path(sys.argv)
    with step("projekt_finns_inte"):
        if os.path.exists(path):
            raise ScriptFailure("Projektet finns redan, skriver inte over: %s" % path)
        if projects.primary:
            projects.primary.close()
    with step("projekt_skapa"):
        proj = projects.create(path, True)
    with step("enhet_valj"):
        dev = pick_device()
    with step("enhet_lagg_till"):
        proj.add("Device", dev.device_id.type, dev.device_id.id, dev.device_id.version)
    with step("hitta_applikation"):
        app = find_application(proj)
        log("APPLIKATION", app.get_name(False))
    with step("bibliotek_manager"):
        libman = app.get_library_manager()
    with step("bibliotek_lista"):
        present = [str(n) for n in libman.get_libraries()]
        log("BIBLIOTEK_FINNS", *present)
    for title in LIBRARIES:
        with step("bibliotek_" + title):
            add_library(libman, present, title)
    with step("bibliotek_egenskaper"):
        log_library_refs(libman)
    for name, kind, text in st_objects():
        with step("objekt_" + name):
            create_object(app, name, kind, text)
    with step("task"):
        add_task(app)
    with step("spara"):
        proj.save()
        log("PROJEKT", "SPARAT", path)
    with step("bygg"):
        app.build()
    with step("bygg_meddelanden"):
        errors = build_errors()
    return errors


def main():
    init_log("bygglogg_steg2")
    quiet_prompts(system, globals())
    try:
        errors = build_project()
    except Exception as e:  # ScriptFailure or a CODESYS API error: already logged by step(); stop, never retry
        log("RESULTAT", "STOPP", type(e).__name__, e)
        dump_messages(system)
        system.exit(2)
        return
    log("RESULTAT", "BYGGE_OK" if errors == 0 else "BYGGE_FEL", "fel=%d" % errors)
    system.exit(0 if errors == 0 else 1)


main()
