(* PLANT MODEL, first half of a step: faults and sensor bits from the levels at the start of the step.
   Writes GVL_Inputs (the sensor image). Wiring: which conveyor each machine's sensors look at (V2 par.2). *)
PROGRAM PRG_PlantSense
VAR
    m : INT;
    o : INT;
    t : LREAL;
    xF : BOOL;
    OUT_BUF : ARRAY[1..6] OF INT := [1, 1, 2, 2, 3, 0];   (* outlet conveyor per machine, 0 = none *)
    IN_BUF : ARRAY[1..6] OF INT := [0, 0, 1, 1, 2, 3];    (* inlet conveyor per machine, 0 = endless supply (V2 par.2) *)
END_VAR

// IMPLEMENTATION
GVL_Plant.lrT := DINT_TO_LREAL(GVL_Run.diStep) * GVL_PlantParam.T_STEP;
t := GVL_Plant.lrT;
FOR m := 1 TO 6 DO
    (* demo scenario faults (DESIGNVAL, PARAMETRAR.md) *)
    xF := FALSE;
    IF GVL_Run.iScenario = 1 AND m = GVL_Line.KOD THEN
        xF := t >= GVL_PlantParam.FAULT_START AND t < GVL_PlantParam.FAULT_START + GVL_PlantParam.KOD_FAULT_DURATION;
    ELSIF GVL_Run.iScenario = 2 AND m = GVL_Line.PALL THEN
        xF := t >= GVL_PlantParam.FAULT_START AND t < GVL_PlantParam.FAULT_START + GVL_PlantParam.PAL_FAULT_DURATION;
    END_IF
    (* blind test input, neutral by default *)
    IF GVL_DONT_READ.DONT_READ_FAULT_MACHINE = m AND t >= GVL_DONT_READ.DONT_READ_FAULT_START_S AND t < GVL_DONT_READ.DONT_READ_FAULT_END_S THEN
        xF := TRUE;
    END_IF
    GVL_Inputs.aMachine[m].xFault := xF;

    o := OUT_BUF[m];
    IF o > 0 THEN
        GVL_Inputs.aMachine[m].xOutFull := GVL_Plant.aLevel[o] >= GVL_Plant.lrCap - GVL_PlantParam.FULL_EPS;
        GVL_Inputs.aMachine[m].xOutBackup2 := GVL_Plant.aLevel[o] > GVL_Plant.aBackup2[o];
        GVL_Inputs.aMachine[m].xOutSlow := GVL_Plant.aLevel[o] >= GVL_Plant.aSlow[o];
    ELSE
        GVL_Inputs.aMachine[m].xOutFull := FALSE;
        GVL_Inputs.aMachine[m].xOutBackup2 := FALSE;
        GVL_Inputs.aMachine[m].xOutSlow := FALSE;
    END_IF
    IF IN_BUF[m] > 0 THEN
        GVL_Inputs.aMachine[m].xInletOk := GVL_Plant.aLevel[IN_BUF[m]] >= GVL_PlantParam.INLET_MIN;
    ELSE
        GVL_Inputs.aMachine[m].xInletOk := TRUE;
    END_IF
END_FOR
END_PROGRAM
