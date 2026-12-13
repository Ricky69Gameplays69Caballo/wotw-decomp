# `__OSReschedule` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers `__OSReschedule` at `0x8008D510`
(48 bytes), implemented as `OSReschedule_UnverifiedDraft` in
`research/unverified_candidates.cpp`.

The assembly reads deferred-reschedule flag `0x80259A4C`; when nonzero it calls
`SelectThread(0)`, otherwise it returns without scheduling. The draft reuses
the host-facing `SelectThread_UnverifiedDraft` adapter from the same source
file.

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The saved snapshot still reports **237
assembly fallbacks**; this draft is not counted as recovered.
