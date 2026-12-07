(* Controller for ONE machine, like the machine's own PLC.
   Reads only its sensor image (stIn) and interlock bits from neighbours. Writes only stOut.
   Behaviour (S3 via R par.3.3 and V2 par.3.1, states S27/S28 via R par.3.4):
   - own failure -> Held / EquipmentFailure
   - outlet conveyor full (back-up 1) -> stop at once, restart only when emptied to back-up 2 -> Suspended / Tailback
   - downstream neighbour without buffer stopped -> Suspended / Tailback (V2 par.2)
   - upstream neighbour without buffer stopped, or inlet empty -> Suspended / Lack
   - leaving Held/Suspended goes through Unholding/Unsuspending for tStart (time UNKNOWN, PARAMETRAR.md)
   - speed steps fast/medium/slow from the outlet conveyor sensors, only if xSpeedSteps *)
FUNCTION_BLOCK FB_Machine
VAR_INPUT
    stIn : ST_MachineIn;
    xReset : BOOL;            (* line reset: back to EXECUTE *)
    xUseBlockLatch : BOOL;    (* machine stops on back-up 1 of its outlet conveyor *)
    xUseInlet : BOOL;         (* machine needs bottles at its inlet *)
    xSpeedSteps : BOOL;       (* three speed steps (labeller, packer) *)
    xDownstreamStop : BOOL;   (* neighbour after me, no buffer between, cannot take bottles *)
    xUpstreamStop : BOOL;     (* neighbour before me, no buffer between, delivers nothing *)
    tStart : TIME;
END_VAR
VAR_OUTPUT
    stOut : ST_MachineOut;
    xBlocked : BOOL;          (* back-up latch: stopped by full outlet until back-up 2 is free *)
END_VAR
VAR
    tonStart : TON;
    eWant : E_PackMLState;
    eWantSub : E_WsSubState;
END_VAR

// IMPLEMENTATION
IF xReset THEN
    stOut.eState := E_PackMLState.EXECUTE;
    stOut.eSub := E_WsSubState.NONE;
    xBlocked := FALSE;
    tonStart(IN := FALSE, PT := tStart);
END_IF

IF xUseBlockLatch THEN
    IF stIn.xOutFull THEN
        xBlocked := TRUE;
    ELSIF NOT stIn.xOutBackup2 THEN
        xBlocked := FALSE;
    END_IF
END_IF

IF stIn.xFault THEN
    eWant := E_PackMLState.HELD;
    eWantSub := E_WsSubState.EQUIPMENT_FAILURE;
ELSIF xBlocked OR xDownstreamStop THEN
    eWant := E_PackMLState.SUSPENDED;
    eWantSub := E_WsSubState.TAILBACK;
ELSIF xUpstreamStop OR (xUseInlet AND NOT stIn.xInletOk) THEN
    eWant := E_PackMLState.SUSPENDED;
    eWantSub := E_WsSubState.LACK;
ELSE
    eWant := E_PackMLState.EXECUTE;
    eWantSub := E_WsSubState.NONE;
END_IF

IF eWant = E_PackMLState.EXECUTE THEN
    IF stOut.eState = E_PackMLState.HELD THEN
        stOut.eState := E_PackMLState.UNHOLDING;
    ELSIF stOut.eState = E_PackMLState.SUSPENDED THEN
        stOut.eState := E_PackMLState.UNSUSPENDING;
    END_IF
    tonStart(IN := stOut.eState = E_PackMLState.UNHOLDING OR stOut.eState = E_PackMLState.UNSUSPENDING, PT := tStart);
    IF tonStart.Q THEN
        stOut.eState := E_PackMLState.EXECUTE;
    END_IF
    stOut.eSub := E_WsSubState.NONE;
ELSE
    stOut.eState := eWant;
    stOut.eSub := eWantSub;
    tonStart(IN := FALSE, PT := tStart);
END_IF

IF stOut.eState = E_PackMLState.EXECUTE AND xSpeedSteps THEN
    IF NOT stIn.xOutBackup2 THEN
        stOut.eSpeed := E_Speed.FAST;
    ELSIF stIn.xOutSlow THEN
        stOut.eSpeed := E_Speed.SLOW;
    ELSE
        stOut.eSpeed := E_Speed.MEDIUM;
    END_IF
ELSE
    stOut.eSpeed := E_Speed.FAST;
END_IF

stOut.xRun := stOut.eState = E_PackMLState.EXECUTE;
END_FUNCTION_BLOCK
