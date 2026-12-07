(* PLANT MODEL, second half of a step: bottle flow from the run commands in GVL_Outputs.
   Same order as demo/sim.py: downstream first, so a full buffer limits the machine before it.
   Flow = MIN(machine speed, bottles available, free space). INS and KOD pass their partner's flow (V2 par.2). *)
PROGRAM PRG_PlantStep
VAR
    m : INT;
    aWant : ARRAY[1..6] OF LREAL;
    lrCap : LREAL;
END_VAR

// IMPLEMENTATION
lrCap := GVL_Plant.lrCap;
FOR m := 1 TO 6 DO
    aWant[m] := GVL_PlantParam.RATED[m] / 3600.0 * F_SpeedFactor(GVL_Outputs.aMachine[m].eSpeed) * GVL_PlantParam.T_STEP;
    GVL_Plant.aFlow[m] := 0.0;
END_FOR

IF GVL_Outputs.aMachine[GVL_Line.PALL].xRun THEN
    GVL_Plant.aFlow[GVL_Line.PALL] := MIN(aWant[GVL_Line.PALL], GVL_Plant.aLevel[3]);
END_IF
IF GVL_Outputs.aMachine[GVL_Line.PACK].xRun THEN
    GVL_Plant.aFlow[GVL_Line.PACK] := MIN(MIN(aWant[GVL_Line.PACK], GVL_Plant.aLevel[2]),
        lrCap - GVL_Plant.aLevel[3] + GVL_Plant.aFlow[GVL_Line.PALL]);
END_IF
IF GVL_Outputs.aMachine[GVL_Line.ET].xRun AND GVL_Outputs.aMachine[GVL_Line.KOD].xRun THEN
    GVL_Plant.aFlow[GVL_Line.ET] := MIN(MIN(aWant[GVL_Line.ET], GVL_Plant.aLevel[1]),
        lrCap - GVL_Plant.aLevel[2] + GVL_Plant.aFlow[GVL_Line.PACK]);
END_IF
GVL_Plant.aFlow[GVL_Line.KOD] := GVL_Plant.aFlow[GVL_Line.ET];
IF GVL_Outputs.aMachine[GVL_Line.FYL].xRun AND GVL_Outputs.aMachine[GVL_Line.INS].xRun THEN
    GVL_Plant.aFlow[GVL_Line.FYL] := MIN(aWant[GVL_Line.FYL], lrCap - GVL_Plant.aLevel[1] + GVL_Plant.aFlow[GVL_Line.ET]);
END_IF
GVL_Plant.aFlow[GVL_Line.INS] := GVL_Plant.aFlow[GVL_Line.FYL];

GVL_Plant.aLevel[1] := GVL_Plant.aLevel[1] + (GVL_Plant.aFlow[GVL_Line.FYL] - GVL_Plant.aFlow[GVL_Line.ET]);
GVL_Plant.aLevel[2] := GVL_Plant.aLevel[2] + (GVL_Plant.aFlow[GVL_Line.KOD] - GVL_Plant.aFlow[GVL_Line.PACK]);
GVL_Plant.aLevel[3] := GVL_Plant.aLevel[3] + (GVL_Plant.aFlow[GVL_Line.PACK] - GVL_Plant.aFlow[GVL_Line.PALL]);
GVL_Plant.lrProduced := GVL_Plant.lrProduced + GVL_Plant.aFlow[GVL_Line.PALL];
END_PROGRAM
