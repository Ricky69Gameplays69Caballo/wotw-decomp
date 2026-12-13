# Card read/status helper — UNVERIFIED first draft

This is an explicitly **UNVERIFIED** control-flow translation of
`func_8009FD8C` at `0x8009FD8C` (380 bytes). It models channel argument
validation, the boot-time card-operation guard, interrupt disable/restore,
channel query outcomes, cached-card results, and status-read/validation
results. Original OS and card helper calls are represented by callbacks.

The output-size mask follows the observed `rlwinm` mask (`0xFC`), and the
status-derived table selection follows the observed rotate/mask operation.
Card status structure semantics and helper behavior remain provisional. The
candidate `CARDReadSectorStatus_FirstDraft` is in
`research/unverified_candidates.cpp`.

No build, compiler, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The latest existing snapshot still reports
237 assembly fallbacks; this unverified routine has not been credited out of
that count.
