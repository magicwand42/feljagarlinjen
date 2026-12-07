(* OUTPUT image. The controller writes it, the plant model only reads it. *)
{attribute 'qualified_only'}
VAR_GLOBAL
    aMachine : ARRAY[1..6] OF ST_MachineOut;
END_VAR
