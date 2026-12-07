(* Weihenstephan sub states (S28 OPC 40600; V2 par.4). Held: EquipmentFailure/ExternalFailure. Suspended: Lack/Tailback. *)
TYPE E_WsSubState :
(
    NONE,
    EQUIPMENT_FAILURE,
    EXTERNAL_FAILURE,
    LACK,
    TAILBACK
);
END_TYPE
