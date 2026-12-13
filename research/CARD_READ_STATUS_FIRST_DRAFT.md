# __CARDReadStatus draft — UNVERIFIED

An explicitly **UNVERIFIED** C++ draft for `__CARDReadStatus` at `0x8009D860`
(240 bytes) is in `research/whole_routine_candidates.cpp`. It selects the EXI
slot, transmits command word `0x83000000`, completes the write, reads one
status byte, completes the read, deselects, and returns zero only when all
observed low-level operations succeed; failures collapse to `-3`.

This is a static source transcription, not an execution-checked result. The
EXI transfer helpers it calls are themselves still assembly fallbacks. No
build or verifier was run; the inventory remains unchanged.
