(* Machine numbering, shared by control and plant. Order: V2 par.2 / R par.2.1. *)
{attribute 'qualified_only'}
VAR_GLOBAL CONSTANT
    FYL : INT := 1;    (* filler + capper, one block *)
    INS : INT := 2;    (* inspection *)
    ET : INT := 3;     (* labeller *)
    KOD : INT := 4;    (* coder *)
    PACK : INT := 5;   (* packer *)
    PALL : INT := 6;   (* palletiser *)
END_VAR
