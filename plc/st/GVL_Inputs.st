(* INPUT image. The plant model writes it, the controller only reads it. *)
{attribute 'qualified_only'}
VAR_GLOBAL
    aMachine : ARRAY[1..6] OF ST_MachineIn;
    xLineReset : BOOL;   (* reset button: all machines back to EXECUTE (start of a run) *)
END_VAR
