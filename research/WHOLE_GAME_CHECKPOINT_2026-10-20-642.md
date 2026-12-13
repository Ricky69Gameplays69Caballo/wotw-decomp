# Checkpoint 642: CARD mount/setup draft

Added a provisional source-level reconstruction for `func_8009FD8C` at
`0x8009FD8C` (0x17C bytes), explicitly marked **UNVERIFIED**. It covers the
visible slot/device checks, cached-control-block path, format/capacity setup,
status/SRAM handling, and transfer setup. Several state transitions remain
provisional. No build or verifier was run; assembly fallbacks remain 237.

Details: `research/FUNC_8009FD8C_FIRST_DRAFT.md`.
