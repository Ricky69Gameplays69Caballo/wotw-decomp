# `OSGetWirelessID` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers `OSGetWirelessID` at
`0x8008CBB0` (132 bytes), implemented as `OSGetWirelessID_UnverifiedDraft`
in `research/unverified_candidates.cpp`.

The assembly acquires the SRAM cache lock, selects a halfword using the input
index from cached SRAM image offset `+0x30`, calls `UnlockSram(0, 0x14)`, and
returns the selected value. The draft uses interrupt and SRAM host callbacks
and adds a host buffer-size guard. As with the adjacent SRAM routines, lock
contention behavior is uncertain: the assembly's alternate base path is not
reproduced by this host abstraction.

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The saved inventory snapshot still reports
**237 assembly fallbacks**; this draft is not counted as recovered.
