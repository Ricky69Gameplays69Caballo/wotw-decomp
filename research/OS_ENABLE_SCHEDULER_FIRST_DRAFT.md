# `OSEnableScheduler` — UNVERIFIED first draft

This explicitly **UNVERIFIED** draft covers the `OSEnableScheduler` symbol at
`0x8008D044`, implemented as `OSEnableScheduler_UnverifiedDraft` in
`research/unverified_candidates.cpp`.

The visible body disables interrupts, reads the scheduler-disable depth from
SDA global `0x80259A50`, decrements it with 32-bit wraparound, restores the
saved interrupt state, and returns the previous depth. The draft takes the
global and OS interrupt routines as host fields.

The saved inventory lists 168 bytes for this fallback, but the visible symbol
ends at `0x8008D080` before the following `UnsetRun` label. The size boundary
may include additional unlabelled code and needs later reconciliation. No
compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The saved inventory snapshot still reports
**237 assembly fallbacks**; this draft is not counted as recovered.
