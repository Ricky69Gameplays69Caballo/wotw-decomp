# `OSGetSoundMode` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers `OSGetSoundMode` at
`0x8008CA8C` (128 bytes), implemented as `OSGetSoundMode_FirstDraft` in
`research/unverified_candidates.cpp`.

The assembly reads the cached SRAM image at `0x801ED6A0`. It disables
interrupts, checks the lock word at `+0x48`, and, if unlocked, stores the
interrupt state at `+0x44` and marks the lock at `+0x48`. If already locked,
it restores the current interrupt state. It then reads bit `0x04` from byte
`+0x13`, calls `UnlockSram(0, 0)`, and returns that bit as 0 or 1.

The draft injects OS/SRAM callbacks and a host-provided cached-image pointer.
It does not reconstruct the surrounding SRAM cache lifecycle or prove that
the host abstraction preserves all interrupt/SRAM locking semantics. The
null-host return is a safety guard for the draft, not an original behavior
claim.

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The saved inventory snapshot still reports
**237 assembly fallbacks**; this draft is not counted as recovered.
