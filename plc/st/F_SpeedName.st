(* Speed step as CSV text. *)
FUNCTION F_SpeedName : STRING(20)
VAR_INPUT
    e : E_Speed;
END_VAR

// IMPLEMENTATION
CASE e OF
E_Speed.MEDIUM: F_SpeedName := 'MEDIUM';
E_Speed.SLOW: F_SpeedName := 'SLOW';
ELSE
    F_SpeedName := 'FAST';
END_CASE
END_FUNCTION
