(* Sensor image for ONE machine. Written by the plant model, read by the controller. *)
TYPE ST_MachineIn :
STRUCT
    xFault : BOOL;       (* machine reports its own equipment failure *)
    xInletOk : BOOL;     (* bottles present at the inlet *)
    xOutFull : BOOL;     (* back-up sensor 1 on the outlet conveyor: full (S3) *)
    xOutBackup2 : BOOL;  (* back-up sensor 2 on the outlet conveyor covered (S3) *)
    xOutSlow : BOOL;     (* slow speed sensor on the outlet conveyor (level UNKNOWN, PARAMETRAR.md) *)
END_STRUCT
END_TYPE
