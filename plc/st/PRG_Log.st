(* Signal log as CSV text in GVL_Log, one line per step, same columns as the Python sim CSV (plc/box/sim_csv.py).
   iCmd: 1 = start a new log + header line, 2 = one line. Reads GVL_Outputs, GVL_Plant and GVL_Run. Never GVL_DONT_READ.
   A line is built in 3 segments (machines 1-3, machines 4-6, buffers + output) so each stays under 255 characters. *)
PROGRAM PRG_Log
VAR_INPUT
    iCmd : INT;
END_VAR
VAR
    sA : STRING(255);
    sB : STRING(255);
    sC : STRING(255);
    m : INT;
    diBase : DINT;
END_VAR

// IMPLEMENTATION
IF iCmd = 1 THEN
    GVL_Log.diRows := 0;
    sA := 't_s';
    sB := '';
    FOR m := 1 TO 3 DO
        sA := CONCAT(sA, CONCAT(CONCAT(',', F_MachineKey(m)), '_state'));
        sA := CONCAT(sA, CONCAT(CONCAT(',', F_MachineKey(m)), '_sub'));
        sA := CONCAT(sA, CONCAT(CONCAT(',', F_MachineKey(m)), '_speed'));
        sA := CONCAT(sA, CONCAT(CONCAT(',', F_MachineKey(m)), '_flow'));
    END_FOR
    FOR m := 4 TO 6 DO
        sB := CONCAT(sB, CONCAT(CONCAT(',', F_MachineKey(m)), '_state'));
        sB := CONCAT(sB, CONCAT(CONCAT(',', F_MachineKey(m)), '_sub'));
        sB := CONCAT(sB, CONCAT(CONCAT(',', F_MachineKey(m)), '_speed'));
        sB := CONCAT(sB, CONCAT(CONCAT(',', F_MachineKey(m)), '_flow'));
    END_FOR
    sC := ',b1,b2,b3,out';
ELSE
    sA := DINT_TO_STRING(GVL_Run.diStep);
    sB := '';
    FOR m := 1 TO 3 DO
        sA := CONCAT(sA, CONCAT(',', F_StateName(GVL_Outputs.aMachine[m].eState)));
        sA := CONCAT(sA, CONCAT(',', F_SubName(GVL_Outputs.aMachine[m].eSub)));
        sA := CONCAT(sA, CONCAT(',', F_SpeedName(GVL_Outputs.aMachine[m].eSpeed)));
        sA := CONCAT(sA, CONCAT(',', LREAL_TO_STRING(GVL_Plant.aFlow[m] / GVL_PlantParam.T_STEP)));
    END_FOR
    FOR m := 4 TO 6 DO
        sB := CONCAT(sB, CONCAT(',', F_StateName(GVL_Outputs.aMachine[m].eState)));
        sB := CONCAT(sB, CONCAT(',', F_SubName(GVL_Outputs.aMachine[m].eSub)));
        sB := CONCAT(sB, CONCAT(',', F_SpeedName(GVL_Outputs.aMachine[m].eSpeed)));
        sB := CONCAT(sB, CONCAT(',', LREAL_TO_STRING(GVL_Plant.aFlow[m] / GVL_PlantParam.T_STEP)));
    END_FOR
    sC := CONCAT(',', LREAL_TO_STRING(GVL_Plant.aLevel[1]));
    sC := CONCAT(sC, CONCAT(',', LREAL_TO_STRING(GVL_Plant.aLevel[2])));
    sC := CONCAT(sC, CONCAT(',', LREAL_TO_STRING(GVL_Plant.aLevel[3])));
    sC := CONCAT(sC, CONCAT(',', LREAL_TO_STRING(GVL_Plant.lrProduced)));
END_IF
IF GVL_Log.diRows >= 1200 THEN
    GVL_Run.xLogError := TRUE;
ELSE
    GVL_Log.diRows := GVL_Log.diRows + 1;
    diBase := 3 * GVL_Log.diRows - 3;
    GVL_Log.aSeg[diBase + 1] := sA;
    GVL_Log.aSeg[diBase + 2] := sB;
    GVL_Log.aSeg[diBase + 3] := sC;
END_IF
END_PROGRAM
