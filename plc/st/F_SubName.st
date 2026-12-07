(* Weihenstephan sub state as CSV text, same spelling as demo/sim.py. NONE = empty field. *)
FUNCTION F_SubName : STRING(20)
VAR_INPUT
    e : E_WsSubState;
END_VAR

// IMPLEMENTATION
CASE e OF
E_WsSubState.EQUIPMENT_FAILURE: F_SubName := 'EquipmentFailure';
E_WsSubState.EXTERNAL_FAILURE: F_SubName := 'ExternalFailure';
E_WsSubState.LACK: F_SubName := 'Lack';
E_WsSubState.TAILBACK: F_SubName := 'Tailback';
ELSE
    F_SubName := '';
END_CASE
END_FUNCTION
