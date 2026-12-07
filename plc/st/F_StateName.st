(* PackML state as CSV text. *)
FUNCTION F_StateName : STRING(20)
VAR_INPUT
    e : E_PackMLState;
END_VAR

// IMPLEMENTATION
CASE e OF
E_PackMLState.CLEARING: F_StateName := 'CLEARING';
E_PackMLState.STOPPED: F_StateName := 'STOPPED';
E_PackMLState.STARTING: F_StateName := 'STARTING';
E_PackMLState.IDLE: F_StateName := 'IDLE';
E_PackMLState.SUSPENDED: F_StateName := 'SUSPENDED';
E_PackMLState.EXECUTE: F_StateName := 'EXECUTE';
E_PackMLState.STOPPING: F_StateName := 'STOPPING';
E_PackMLState.ABORTING: F_StateName := 'ABORTING';
E_PackMLState.ABORTED: F_StateName := 'ABORTED';
E_PackMLState.HOLDING: F_StateName := 'HOLDING';
E_PackMLState.HELD: F_StateName := 'HELD';
E_PackMLState.UNHOLDING: F_StateName := 'UNHOLDING';
E_PackMLState.SUSPENDING: F_StateName := 'SUSPENDING';
E_PackMLState.UNSUSPENDING: F_StateName := 'UNSUSPENDING';
E_PackMLState.RESETTING: F_StateName := 'RESETTING';
E_PackMLState.COMPLETING: F_StateName := 'COMPLETING';
E_PackMLState.COMPLETE: F_StateName := 'COMPLETE';
END_CASE
END_FUNCTION
