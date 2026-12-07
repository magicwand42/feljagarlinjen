(* PLANT MODEL: start values for a run. Same formulas as demo/parametrar.py and demo/sim.py. *)
PROGRAM PRG_PlantInit
VAR
    i : INT;
    m : INT;
END_VAR

// IMPLEMENTATION
GVL_Plant.lrCap := GVL_PlantParam.CAP_MIN * GVL_PlantParam.BOTTLENECK / 60.0;
FOR i := 1 TO 3 DO
    (* back-up 2 so that emptying a full buffer takes the S3 wait time (KALIBRERAD, PARAMETRAR.md) *)
    GVL_Plant.aBackup2[i] := GVL_Plant.lrCap - GVL_PlantParam.DRAIN_WAIT[i] * GVL_PlantParam.RATED[GVL_PlantParam.DRAINED_BY[i]] / 3600.0;
    GVL_Plant.aSlow[i] := (GVL_Plant.aBackup2[i] + GVL_Plant.lrCap) / 2.0;
    (* one step of flow already on the way, so the line starts in balance (sim.py) *)
    GVL_Plant.aLevel[i] := GVL_PlantParam.BOTTLENECK / 3600.0 * GVL_PlantParam.T_STEP;
END_FOR
FOR m := 1 TO 6 DO
    GVL_Plant.aFlow[m] := 0.0;
END_FOR
GVL_Plant.lrProduced := 0.0;
GVL_Plant.lrT := 0.0;
IF GVL_Run.iScenario = 1 THEN
    GVL_Plant.lrEnd := GVL_PlantParam.KOD_END;
ELSIF GVL_Run.iScenario = 2 THEN
    GVL_Plant.lrEnd := GVL_PlantParam.PAL_END;
ELSE
    GVL_Plant.lrEnd := GVL_PlantParam.NORMAL_END;
END_IF
END_PROGRAM
