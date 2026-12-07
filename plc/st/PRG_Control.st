(* CONTROL. Reads GVL_Inputs, writes GVL_Outputs. Never reads GVL_Plant, GVL_PlantParam or GVL_DONT_READ
   (checked by plc/tests/test_boundary.py).
   Wiring per V2 par.2: FYL+INS -> B1 -> ET+KOD -> B2 -> PACK -> B3 -> PALL. No buffer inside FYL+INS and ET+KOD.
   Call order: KOD before ET, because ET reads fbKod.xBlocked from this cycle. *)
PROGRAM PRG_Control
VAR
    fbFyl : FB_Machine;
    fbIns : FB_Machine;
    fbEt : FB_Machine;
    fbKod : FB_Machine;
    fbPack : FB_Machine;
    fbPall : FB_Machine;
    (* Time in Unholding/Unsuspending is 3 s (UNKNOWN demo value, PARAMETRAR.md). With a 1000 ms task the TON is
       sampled once per second, so PT = 3 s would sit exactly on a cycle edge and jitter of a few ms decides
       between 3 and 4 s. PT = 2.5 s gives exactly 3 cycles = 3 s as long as task jitter stays below +-0.25 s (DESIGNVAL). *)
    tStart : TIME := T#2S500MS;
END_VAR

// IMPLEMENTATION
fbFyl(stIn := GVL_Inputs.aMachine[GVL_Line.FYL], xReset := GVL_Inputs.xLineReset, tStart := tStart,
    xUseBlockLatch := TRUE, xUseInlet := FALSE, xSpeedSteps := FALSE,
    xDownstreamStop := FALSE, xUpstreamStop := FALSE);
fbIns(stIn := GVL_Inputs.aMachine[GVL_Line.INS], xReset := GVL_Inputs.xLineReset, tStart := tStart,
    xUseBlockLatch := TRUE, xUseInlet := FALSE, xSpeedSteps := FALSE,
    xDownstreamStop := FALSE, xUpstreamStop := GVL_Inputs.aMachine[GVL_Line.FYL].xFault);
fbKod(stIn := GVL_Inputs.aMachine[GVL_Line.KOD], xReset := GVL_Inputs.xLineReset, tStart := tStart,
    xUseBlockLatch := TRUE, xUseInlet := TRUE, xSpeedSteps := FALSE,
    xDownstreamStop := FALSE, xUpstreamStop := GVL_Inputs.aMachine[GVL_Line.ET].xFault);
fbEt(stIn := GVL_Inputs.aMachine[GVL_Line.ET], xReset := GVL_Inputs.xLineReset, tStart := tStart,
    xUseBlockLatch := FALSE, xUseInlet := TRUE, xSpeedSteps := TRUE,
    xDownstreamStop := GVL_Inputs.aMachine[GVL_Line.KOD].xFault OR fbKod.xBlocked, xUpstreamStop := FALSE);
fbPack(stIn := GVL_Inputs.aMachine[GVL_Line.PACK], xReset := GVL_Inputs.xLineReset, tStart := tStart,
    xUseBlockLatch := TRUE, xUseInlet := TRUE, xSpeedSteps := TRUE,
    xDownstreamStop := FALSE, xUpstreamStop := FALSE);
fbPall(stIn := GVL_Inputs.aMachine[GVL_Line.PALL], xReset := GVL_Inputs.xLineReset, tStart := tStart,
    xUseBlockLatch := FALSE, xUseInlet := TRUE, xSpeedSteps := FALSE,
    xDownstreamStop := FALSE, xUpstreamStop := FALSE);

GVL_Outputs.aMachine[GVL_Line.FYL] := fbFyl.stOut;
GVL_Outputs.aMachine[GVL_Line.INS] := fbIns.stOut;
GVL_Outputs.aMachine[GVL_Line.ET] := fbEt.stOut;
GVL_Outputs.aMachine[GVL_Line.KOD] := fbKod.stOut;
GVL_Outputs.aMachine[GVL_Line.PACK] := fbPack.stOut;
GVL_Outputs.aMachine[GVL_Line.PALL] := fbPall.stOut;
END_PROGRAM
