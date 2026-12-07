(* Output image for ONE machine. Written by the controller, read by the plant model and the logger. *)
TYPE ST_MachineOut :
STRUCT
    xRun : BOOL;              (* run command: machine transports bottles *)
    eSpeed : E_Speed;         (* speed set point *)
    eState : E_PackMLState;   (* PackML state (status tag) *)
    eSub : E_WsSubState;      (* Weihenstephan sub state (status tag) *)
END_STRUCT
END_TYPE
