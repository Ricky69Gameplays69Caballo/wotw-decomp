# `OSSetSoundMode` — UNVERIFIED first draft

This explicitly **UNVERIFIED** source draft covers `OSSetSoundMode` at
`0x8008CB0C` (164 bytes), implemented as `OSSetSoundMode_UnverifiedDraft` in
`research/unverified_candidates.cpp`.

The assembly derives the requested sound-mode bit from the caller's low bit,
disables interrupts, and acquires the SRAM cache lock when available. It
compares that bit with bit `0x04` of cached SRAM byte `+0x11`. If unchanged, it
calls `UnlockSram(0, 0)`; otherwise it updates only that bit and calls
`UnlockSram(1, 0)` to request a commit. The host callbacks represent interrupt
control and the SRAM unlock/commit boundary.

This draft does not establish the surrounding SRAM cache lifecycle or prove
that the host callback layer preserves every lock and interrupt edge case.
No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The saved inventory snapshot still reports
**237 assembly fallbacks**; this draft is not counted as recovered.
