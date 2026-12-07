(* Test harness, called by MainTask every 1000 ms (one cycle = one simulated step of T_STEP = 1 s, DESIGNVAL).
   Per step, same order as demo/sim.py: sensors -> control -> flow -> log. *)
PROGRAM PLC_PRG
VAR
    rtStart : R_TRIG;
END_VAR

// IMPLEMENTATION
rtStart(CLK := GVL_Run.xStart);
IF rtStart.Q THEN
    PRG_PlantInit();
    GVL_Run.diStep := 0;
    GVL_Run.xDone := FALSE;
    GVL_Run.xLogError := FALSE;
    GVL_Run.xRunning := TRUE;
    GVL_Inputs.xLineReset := TRUE;
    PRG_Log(iCmd := 1);
END_IF

IF GVL_Run.xRunning THEN
    PRG_PlantSense();
    PRG_Control();
    GVL_Inputs.xLineReset := FALSE;
    PRG_PlantStep();
    PRG_Log(iCmd := 2);
    IF GVL_Plant.lrT >= GVL_Plant.lrEnd - 0.5 * GVL_PlantParam.T_STEP THEN
        GVL_Run.xRunning := FALSE;
        GVL_Run.xDone := TRUE;
    ELSE
        GVL_Run.diStep := GVL_Run.diStep + 1;
    END_IF
END_IF
END_PROGRAM
