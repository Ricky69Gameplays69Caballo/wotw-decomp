# `OSGetGbsMode` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers `OSGetGbsMode` at `0x8008CCE0`
(112 bytes), implemented as `OSGetGbsMode_UnverifiedDraft` in
`research/unverified_candidates.cpp`.

The body acquires the SRAM cache lock, reads a halfword at cached SRAM image
offset `+0x3C`, and calls `UnlockSram(0, 0x14)` before returning it. The draft
uses the SRAM host abstraction shared with the setter and includes a bounds
guard for native memory safety.

The original lock-contention branch appears to select a different base pointer
before the load; this host draft consistently reads from the supplied SRAM
image and therefore leaves that path unresolved. No compiler, build, test,
verifier, emulator, original-code execution, or inventory regeneration was
run. The saved inventory snapshot still reports **237 assembly fallbacks**;
this draft is not counted as recovered.
