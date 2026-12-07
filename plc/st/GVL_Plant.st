(* Plant model internal state. Only the plant model writes it. The controller never touches it.
   The logger reads it (simulated measurement for the signal log). *)
{attribute 'qualified_only'}
VAR_GLOBAL
    lrT : LREAL;                              (* simulated time, s *)
    lrEnd : LREAL;                            (* end of this run, s *)
    lrCap : LREAL;                            (* bottles per buffer (back-up 1 = full) *)
    aLevel : ARRAY[1..3] OF LREAL;            (* bottles on conveyor B1..B3 *)
    aBackup2 : ARRAY[1..3] OF LREAL;          (* level of back-up sensor 2, KALIBRERAD (PARAMETRAR.md) *)
    aSlow : ARRAY[1..3] OF LREAL;             (* level of slow speed sensor, UNKNOWN: half way back-up 2 .. full *)
    aFlow : ARRAY[1..6] OF LREAL;             (* bottles per step through each machine *)
    lrProduced : LREAL;                       (* bottles out of the palletiser *)
END_VAR
