(* PackML states, all 17 (S27 OPC 30050; V2 par.4). Numeric values: no claim.
   The demo scenarios only use EXECUTE, HELD, SUSPENDED, UNHOLDING, UNSUSPENDING (PARAMETRAR.md "Tillstand"). *)
TYPE E_PackMLState :
(
    CLEARING,
    STOPPED,
    STARTING,
    IDLE,
    SUSPENDED,
    EXECUTE,
    STOPPING,
    ABORTING,
    ABORTED,
    HOLDING,
    HELD,
    UNHOLDING,
    SUSPENDING,
    UNSUSPENDING,
    RESETTING,
    COMPLETING,
    COMPLETE
);
END_TYPE
