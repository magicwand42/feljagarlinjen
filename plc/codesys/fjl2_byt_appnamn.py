# encoding:utf-8
"""DISABLED. Do not run.

app.rename under --noUI failed twice with StandardError: Operation cancelled by user.
  1) first build run, immediately after the rename step (bygglogg_steg2_20261207_130511)
  2) isolated script, STEG|byt_namn, RAD|...|fjl2_byt_appnamn.py|39|rename_app
     (bytnamnlogg_steg2_20261207_140529.txt)

ScriptObject.html documents obj.rename(name), but not whether it shows a prompt, or whether that prompt
has a default. ScriptSystem.html: a prompt without a default throws under --noUI.
The application stays named "Application". The run script downloads it under that name (see KOMMANDON.md).
This file overwrites the old script on the PC so a leftover command cannot call rename again.
"""
from __future__ import print_function

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
from fjl2_common import init_log, log  # noqa: E402
from scriptengine import *  # noqa: F401,F403,E402


def main():
    init_log("bytnamnlogg_steg2")
    log("RESULTAT", "OVERHOPPAD",
        "namnbyte avstangt: app.rename under --noUI gav Operation cancelled by user "
        "(bytnamnlogg_steg2_20261207_140529). Ingen omdopning goros.")
    system.exit(2)


main()
