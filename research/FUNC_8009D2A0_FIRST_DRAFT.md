# func_8009D2A0 embedded callback drafts — UNVERIFIED

The `0x8009D2A0` assembly span contains four local callbacks after its stream
state dispatcher. Explicitly **UNVERIFIED** drafts were added to
`research/whole_routine_candidates.cpp`:

- `CARDStreamAbortCallback_Unverified` for `0x8009D484`: clears a CARD slot,
  releases it, cancels the alarm, and dispatches cancellation callbacks.
- `CARDStreamReadRetryCallback_Unverified` for `0x8009D55C`: performs the
  readiness check, reads CARD status, retries the status-dependent operation,
  unlocks on the observed error paths, and dispatches the stored callback.
- `EXICompletionCallback_Unverified` for `0x8009D674`: deselects/unlocks EXI,
  probes when deselection succeeds, and sends the completion result.
- `EXIProbeCompletionCallback_Unverified` for `0x8009D71C`: probes EXI and
  delivers either success or `-3` to the pending callback.

Together with `func_8009D2A0_Unverified`, this covers the recognizable control
flow across the inventory span, but remains a source-level approximation.
External routine effects, embedded callback calling conventions, and exact
error paths are unverified. No build or verifier was run; do not change the
assembly fallback count.
