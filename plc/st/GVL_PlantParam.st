(* Plant model parameters. Same values as demo/parametrar.py; status and source per row in demo/PARAMETRAR.md.
   Index 1..6 = GVL_Line numbering, buffers 1..3 = B1 (after inspection), B2 (after coder), B3 (after packer). *)
{attribute 'qualified_only'}
VAR_GLOBAL CONSTANT
    T_STEP : LREAL := 1.0;                   (* s per step, DESIGNVAL (V2 par.7.6). Was DT: DT is a reserved keyword (DATE_AND_TIME), official date/time page. *)
    (* rated speed, bottles/h: KALLA R par.1 Table 1 [S3]. INS and KOD: UNKNOWN, pass partner flow (0 = unused) *)
    RATED : ARRAY[1..6] OF LREAL := [34000.0, 0.0, 37400.0, 0.0, 40800.0, 44200.0];
    BOTTLENECK : LREAL := 34000.0;           (* filler, KALLA [S3] *)
    CAP_MIN : LREAL := 3.0;                  (* buffer capacity in minutes at bottleneck rate, DESIGNVAL (R par.3.2 [S2]) *)
    DRAIN_WAIT : ARRAY[1..3] OF LREAL := [150.0, 40.0, 22.0];   (* s, KALLA R par.3.2/3.3 [S3], used to calibrate back-up 2 *)
    DRAINED_BY : ARRAY[1..3] OF INT := [3, 5, 6];               (* ET drains B1, PACK drains B2, PALL drains B3 *)
    SPEED_MEDIUM : LREAL := 0.80;            (* share of rated speed, UNKNOWN (demo value) *)
    SPEED_SLOW : LREAL := 0.50;              (* share of rated speed, UNKNOWN (demo value) *)
    INLET_MIN : LREAL := 0.5;                (* bottles: below this the inlet sensor reads empty, UNKNOWN (sim.py threshold) *)
    FULL_EPS : LREAL := 0.000001;            (* numeric tolerance for back-up 1, same as sim.py *)
    FAULT_START : LREAL := 120.0;            (* s, DESIGNVAL (V2 par.7.6) *)
    KOD_FAULT_DURATION : LREAL := 360.0;     (* s, DESIGNVAL *)
    KOD_END : LREAL := 960.0;                (* s, run length coder scenario, DESIGNVAL *)
    PAL_FAULT_DURATION : LREAL := 600.0;     (* s, DESIGNVAL *)
    PAL_END : LREAL := 1080.0;               (* s, run length palletiser scenario, DESIGNVAL *)
    NORMAL_END : LREAL := 300.0;             (* s, run length scenario 0 (no fault), DESIGNVAL *)
END_VAR
