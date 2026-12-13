# EXI probe state helper — UNVERIFIED first draft

This is an explicitly **UNVERIFIED** translation draft of
`func_8008F6E4` at `0x8008F6E4` (372 bytes). It models the special channel-2
success, channel device-record lookup, interrupt-protected EXI status checks,
probe-register reset bits, per-channel probe timer clearing, and timeout-based
result selection.

The EXI register accesses, interrupt services, and OS time/wait sequence are
represented by host callbacks. The timebase scale preserves the observed
high-word multiply by `0x10624DD3`, followed by a six-bit shift. This remains
an incomplete behavioral translation: callback semantics and exact register
side effects are provisional. Source is
`EXIProbeState_FirstDraft` in `research/unverified_candidates.cpp`.

No build, compiler, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The latest existing snapshot still reports
237 assembly fallbacks; no credit is applied for this draft.
