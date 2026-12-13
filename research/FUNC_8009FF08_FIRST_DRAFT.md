# func_8009FF08 draft — UNVERIFIED

Added a provisional, explicitly **UNVERIFIED** source reconstruction for
`func_8009FF08` at `0x8009FF08` (0x40C bytes) in
`research/whole_routine_candidates.cpp`. The assembly shows a CARD mount
worker that negotiates the card format, initializes the per-slot control
block, reads card status, updates or checks SRAM metadata, and schedules a
0x2000-byte transfer through `__CARDMountCallback`.

This draft expresses those major state paths in C++, but callback arguments,
some control-block transitions, and low-level cleanup behavior remain
provisional. It was not built or compared against the original; the assembly
fallback remains uncredited.
