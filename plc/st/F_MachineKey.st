(* Column prefix per machine, identical to the Python sim CSV (plc/box/sim_csv.py). *)
FUNCTION F_MachineKey : STRING(20)
VAR_INPUT
    m : INT;
END_VAR

// IMPLEMENTATION
CASE m OF
1: F_MachineKey := 'fyllare';
2: F_MachineKey := 'inspektion';
3: F_MachineKey := 'etiketterare';
4: F_MachineKey := 'kodare';
5: F_MachineKey := 'packare';
6: F_MachineKey := 'palletiserare';
ELSE
    F_MachineKey := 'okand';
END_CASE
END_FUNCTION
