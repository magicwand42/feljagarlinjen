(* Test harness: written by the run script (online write), read by PLC_PRG. *)
{attribute 'qualified_only'}
VAR_GLOBAL
    iScenario : INT := 0;    (* 0 = normal run, 1 = coder stop (--kodare), 2 = palletiser stop (--pall) *)
    xStart : BOOL;           (* rising edge starts a run from t = 0 *)
    xRunning : BOOL;
    xDone : BOOL;
    diStep : DINT;           (* simulated seconds so far *)
    xLogError : BOOL;        (* TRUE if the log rows do not fit in GVL_Log.aRow *)
END_VAR
