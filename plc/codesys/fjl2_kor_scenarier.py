# encoding:utf-8
"""Step 2b: download Feljagarlinjen.project to CODESYS Control Win V3 x64, run the coder and palletiser
scenarios on the real SoftPLC, and read the two CSV signal logs out of the PLC's memory (GVL_Log) and save them in plc\\bevis\\.

Requires: fjl2_bygg_projekt.py ended with RESULTAT|BYGGE_OK, Control Win is running (tray icon: Start PLC).
Login, if the runtime has user management: environment variables FJL_PLC_USER and FJL_PLC_PASS in the same
PowerShell window (never written to a file).
Takes about 35 minutes: 961 + 1081 cycles of 1 s plus overhead.
Exit code: 0 = both CSV fetched, 1 = stopped with a known reason (RESULTAT|FEL), 2 = unexpected API error (RESULTAT|STOPP).

Downloads the project application under its existing name ("Application"). login(OnlineChangeOption.Never,
delete_foreign_apps=False): Never = "a full download is forced" (ScriptOnline.html); False = do not delete
*other* applications. A full download under the name Application replaces the application that is already on the
runtime under that name (UNKNOWN: the docs do not say this in those words; they only describe the two parameters).
Name guard: if the application is called "Application", the script refuses unless FJL_TILLAT_STANDARDNAMN=ja is set
in the same PowerShell window. Anton's yes to the run command in KOMMANDON.md (which states the replacement in
plain language) is the gate. There is no rename: app.rename under --noUI failed twice
(bytnamnlogg_steg2_20261207_140529.txt).
Every API call is wrapped in `step(...)`: STEG|name|START and OK or FEL|exception type|message|RAD lines.

API sources (https://content.helpme-codesys.com/en/ScriptingEngine/):
  projects.open, proj.active_application (get and set)       ScriptProjects.html, ScriptProject.html
  obj.get_name()                                                ScriptObject.html
  system.script_prompt_handling, log_prompt_details             ScriptSystem.html
  online.gateways, ScriptGateway.find_address_by_ip            ScriptOnline.html
  device.set_gateway_and_address                               ScriptDeviceObject.html
  online.set_default_credentials, online.create_online_application
  onlineapp.login(OnlineChangeOption, delete_foreign_apps), start, application_state, ApplicationState
  onlineapp.set_prepared_value, write_prepared_values, read_value, logout
  onlineapp.read_value(expression) -> str, read_values(expressions) -> list[str]   ScriptOnline.html ("Monitoring must be enabled")
  system.delay, system.exit                                     ScriptSystem.html
  System.Net.IPAddress (.NET, used in IronPython)              https://learn.microsoft.com/dotnet/api/system.net.ipaddress.parse
"""
from __future__ import print_function

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
from fjl2_common import (BEVIS_DIR, DEFAULT_APP_NAME, ScriptFailure, dump_messages, find_application,  # noqa: E402
                         init_log, log, open_project, project_path, quiet_prompts, step)
from scriptengine import *  # noqa: F401,F403,E402

SCENARIOS = [(1, "kodare", 960), (2, "pall", 1080)]   # GVL_Run.iScenario, name, simulated seconds (PARAMETRAR.md)
POLL_MS = 10000
PROBE_TEXT = "PROBE,1"   # GVL_Log.sProbe initial value
READ_CHUNK = 100         # expressions per read_values call (DESIGNVAL)
SLACK_S = 300   # extra wait per run before giving up (DESIGNVAL)


def norm(v):
    """'TRUE', 'BOOL#TRUE' or 'DINT#12' -> 'TRUE' / '12' (exact format UNKNOWN, step 1 doc)."""
    return str(v).split("#")[-1].strip().upper()


def local_gateway(proj):
    from System.Net import IPAddress
    dev = [o for o in proj.get_children(False) if o.is_device][0]
    gw = online.gateways[0]
    addr = gw.find_address_by_ip(IPAddress.Parse("127.0.0.1"))
    dev.set_gateway_and_address(gw, addr)
    log("GATEWAY", gw.name, addr)


def pick_application(proj):
    app = find_application(proj)
    name = app.get_name(False)
    log("APPLIKATION", name)
    if name == DEFAULT_APP_NAME and os.environ.get("FJL_TILLAT_STANDARDNAMN") != "ja":
        raise ScriptFailure("Applikationen heter '%s'. Kontrollera runtimens appar (KOMMANDON.md) och satt "
                            "FJL_TILLAT_STANDARDNAMN=ja. Nedladdningen ersatter da appen som ligger pa runtime under namnet Application." % name)
    proj.active_application = app
    return app


def credentials():
    user = os.environ.get("FJL_PLC_USER")
    if user:
        online.set_default_credentials(user, os.environ.get("FJL_PLC_PASS", ""))
        log("INLOGG", "anvandare", user)
    else:
        log("INLOGG", "ingen FJL_PLC_USER, forsoker utan")


def write(oa, expr, value):
    oa.set_prepared_value(expr, value)
    oa.write_prepared_values()
    log("SKRIV", expr, value)


def run_scenario(oa, number, name, sim_seconds):
    write(oa, "GVL_Run.xStart", "FALSE")
    system.delay(2000)
    write(oa, "GVL_Run.iScenario", str(number))
    write(oa, "GVL_Run.xStart", "TRUE")
    started = time.time()
    while time.time() - started < sim_seconds + SLACK_S:
        system.delay(POLL_MS)
        done, cyc, err = [norm(oa.read_value(e)) for e in ("GVL_Run.xDone", "GVL_Run.diStep", "GVL_Run.xLogError")]
        log("LOPER", name, "steg=%s" % cyc, "klar=%s" % done, "loggfel=%s" % err)
        if err == "TRUE":
            raise ScriptFailure("PLC:n fick inte plats med loggraderna (GVL_Run.xLogError)")
        if done == "TRUE" and cyc == str(sim_seconds):
            log("SCENARIO", name, "KLART", "%.0f s vaggklocka" % (time.time() - started))
            write(oa, "GVL_Run.xStart", "FALSE")
            return
    raise ScriptFailure("Scenario %s blev inte klart i tid" % name)


def plc_text(raw):
    """STRING value from read_value -> text. The exact format is UNKNOWN (ScriptOnline.html: returns str);
    strip the quotes or 'STRING#' prefix if present. The probe shows the real format before the long run."""
    s = str(raw).strip()
    if s.upper().startswith("STRING#"):
        s = s[len("STRING#"):]
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "'\"":
        s = s[1:-1]
    return s


def probe(oa):
    """Read GVL_Log.sProbe ('PROBE,1' in the PLC) and stop in seconds if a STRING does not read back as expected."""
    raw = oa.read_value("GVL_Log.sProbe")
    log("PROBE", "ratt=%r" % (raw,), "tolkad=%r" % plc_text(raw))
    if plc_text(raw) != PROBE_TEXT:
        raise ScriptFailure("read_value gav inte '%s' for GVL_Log.sProbe, utan %r. Ingen lang korning startad."
                            % (PROBE_TEXT, raw))


def read_lines(oa, name, sim_seconds):
    """Read GVL_Log.aSeg (3 segments per CSV line, see GVL_Log.st) after xDone and check the shape loudly."""
    rows = int(norm(oa.read_value("GVL_Log.diRows")))
    if rows != sim_seconds + 2:
        raise ScriptFailure("GVL_Log.diRows = %d, vantade %d (header + %d s)" % (rows, sim_seconds + 2, sim_seconds + 1))
    exprs = ["GVL_Log.aSeg[%d]" % i for i in range(1, 3 * rows + 1)]
    segs = []
    for i in range(0, len(exprs), READ_CHUNK):
        segs.extend(plc_text(v) for v in oa.read_values(tuple(exprs[i:i + READ_CHUNK])))
    if len(segs) != len(exprs):
        raise ScriptFailure("read_values gav %d varden, vantade %d" % (len(segs), len(exprs)))
    lines = ["".join(segs[i:i + 3]) for i in range(0, len(segs), 3)]
    if not lines[0].startswith("t_s,"):
        raise ScriptFailure("Rubrikraden borjar inte med 't_s,': %r" % lines[0][:40])
    width = lines[0].count(",")
    for n, line in enumerate(lines[1:]):
        if line.count(",") != width or line.split(",")[0] != str(n):
            raise ScriptFailure("Rad %d har fel form: %r" % (n, line[:60]))
    return lines


def save_csv(lines, name):
    if not os.path.isdir(BEVIS_DIR):
        os.makedirs(BEVIS_DIR)
    local = os.path.join(BEVIS_DIR, "plc_%s_%s.csv" % (name, time.strftime("%Y%m%d_%H%M%S")))
    with open(local, "wb") as f:
        f.write(("\n".join(lines) + "\n").encode("latin-1"))
    log("CSV", "->", local, "%d rader" % len(lines), "%d byte" % os.path.getsize(local))
    return local


def main():
    init_log("korlogg_steg2")
    quiet_prompts(system, globals())
    code = 0
    try:
        with step("sokvag"):
            path = project_path(sys.argv)
        with step("projekt_oppna"):
            proj = open_project(projects, path)
        with step("applikation_vald"):
            app = pick_application(proj)
        with step("gateway"):
            local_gateway(proj)
        with step("inloggningsuppgifter"):
            credentials()
        with step("online_app_skapa"):
            oa = online.create_online_application(app)
        with step("login_ladda_ned"):
            # ScriptOnline.html: login(change_option, delete_foreign_apps).
            # OnlineChangeOption.Never = "Online change shall never be performed. In that case a full download is forced."
            # delete_foreign_apps=False: other applications are not deleted.
            # UNKNOWN: whether replacing an already loaded Application shows a prompt, and whether that prompt has a
            # default (without a default, --noUI throws; ScriptPromptHandling.SuppressPrompts, ScriptSystem.html).
            log("LOGIN", "parametrar", "OnlineChangeOption.Never", "delete_foreign_apps=False",
                "app=%s" % app.get_name(False),
                "full_nedladdning_ersatter_appen_med_samma_namn_pa_runtime")
            oa.login(OnlineChangeOption.Never, False)
            log("LOGIN", "OK", "state=%s" % oa.application_state)
        with step("start"):
            # ScriptOnline.html: start() "Starts this application." Raises TimeoutException if it takes too long.
            # UNKNOWN: whether start() shows a prompt if another application is already running.
            log("APP", "FORE_START", oa.application_state)
            if not oa.application_state == ApplicationState.run:
                oa.start()
            log("APP", "EFTER_START", oa.application_state)
        with step("probe_strang"):
            probe(oa)
        for number, name, seconds in SCENARIOS:
            with step("scenario_" + name):
                run_scenario(oa, number, name, seconds)
            with step("hamta_csv_" + name):
                save_csv(read_lines(oa, name, seconds), name)
        log("RESULTAT", "KORNING_OK", "2/2 CSV hamtade")
        with step("logout"):
            oa.logout()
    except ScriptFailure as e:
        log("RESULTAT", "FEL", e)
        code = 1
    except Exception as e:  # CODESYS/.NET API error: already logged by step(); stop, never retry
        log("RESULTAT", "STOPP", type(e).__name__, e)
        dump_messages(system)
        code = 2
    system.exit(code)


main()
