# SI register polling handler first draft

Status: **UNVERIFIED**. Static draft for `SIRegisterPollingHandler` at
`0x800915DC`, listed in the saved inventory as a 204-byte assembly fallback.
No build, verifier, emulator, or original-code execution was run. It receives
no inventory credit.

Candidate source is `SIRegisterPollingHandler` in
`research/whole_routine_candidates.cpp`.

## Reconstructed flow

1. Disable interrupts and retain the prior interrupt state.
2. Scan the four words at `0x801EE380` for the supplied value. If already
   present, restore interrupts and return 1 without changing the table or
   notifying the polling worker.
3. Otherwise scan the same four slots for the first zero word. Store the value
   there, call `func_80091544(1)`, restore interrupts, and return 1.
4. If all four words are occupied, restore interrupts and return 0.

The order of the duplicate scan before the zero-slot scan is preserved. Thus a
zero argument matches an empty word and returns success immediately, as the
visible branch structure dictates. The registered table appears to hold four
polling callback pointers; that role name is inferred from the routine and
callers, not proven here.

## Unverified limits

- OS interrupt operations use the recovered call addresses
  `0x8008B060`/`0x8008B088`, and the worker notification uses `0x80091544`;
  side effects, races and callback scheduling are not tested.
- The return values, duplicate handling, full-table behavior and zero argument
  are transcribed from static branches only.
- The table's semantic type and lifecycle beyond this entry point are not
  established by this draft.

The saved inventory remains at **237 assembly fallbacks**. The next fallback by
address is `SIInit` at `0x8009179C` (180 bytes).
