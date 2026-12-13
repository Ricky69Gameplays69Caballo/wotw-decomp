# func_8009FD8C draft — UNVERIFIED

Added an explicitly **UNVERIFIED** source-level draft for `func_8009FD8C` at
`0x8009FD8C` (0x17C bytes) in `research/whole_routine_candidates.cpp`. The
assembly shows a CARD mount/setup path: slot and device checks, a fast path for
an existing control block, format/capacity derivation, card status handling,
SRAM metadata checks, and asynchronous transfer setup.

The card-state transitions and some low-level calls in this draft remain
provisional. It was not built or compared with the original. The assembly
fallback remains uncredited.
