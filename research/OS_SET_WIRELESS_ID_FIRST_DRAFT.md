# `OSSetWirelessID` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers `OSSetWirelessID` at
`0x8008CC34` (172 bytes), implemented as `OSSetWirelessID_UnverifiedDraft`
in `research/unverified_candidates.cpp`.

The assembly selects a halfword in the cached SRAM image using the supplied
index, compares it with the low 16 bits of the requested ID, conditionally
writes the value, and calls `UnlockSram` with commit flag 1 when changed or 0
when unchanged; the second argument is `0x14` in both paths. Interrupt and
unlock operations are exposed as host callbacks. The draft adds a host-buffer
bounds guard, which is a portability safeguard and not claimed as original
behavior.

The lock-contention path and SRAM table bounds are not differentially checked;
the SRAM offsets and call arguments are transcribed from assembly, but this
draft does not prove the host abstraction matches the SDK's memory semantics.
No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The saved inventory snapshot still reports
**237 assembly fallbacks**; this draft is not counted as recovered.
