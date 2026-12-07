(* Signal log kept in PLC memory. Written by PRG_Log, read after the run by the run script (read_values). No file library.
   One CSV line = 3 text segments, because CONCAT returns at most 255 characters (Standard library, STRING(255)):
   line L (1 = header, n + 2 = simulated second n) is aSeg[3*L-2] + aSeg[3*L-1] + aSeg[3*L], joined without separator.
   diRows = number of lines. Capacity 1200 lines (longest run 1081 s + header = 1082).
   sProbe: constant text the run script reads first, to check the value format before a 35 minute run. *)
{attribute 'qualified_only'}
VAR_GLOBAL
    aSeg : ARRAY[1..3600] OF STRING(255);
    diRows : DINT;
    sProbe : STRING(20) := 'PROBE,1';
END_VAR
