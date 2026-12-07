(* Share of rated speed per speed step. MEDIUM/SLOW values UNKNOWN (demo values, PARAMETRAR.md). Plant side. *)
FUNCTION F_SpeedFactor : LREAL
VAR_INPUT
    eSpeed : E_Speed;
END_VAR

// IMPLEMENTATION
CASE eSpeed OF
E_Speed.MEDIUM:
    F_SpeedFactor := GVL_PlantParam.SPEED_MEDIUM;
E_Speed.SLOW:
    F_SpeedFactor := GVL_PlantParam.SPEED_SLOW;
ELSE
    F_SpeedFactor := 1.0;
END_CASE
END_FUNCTION
