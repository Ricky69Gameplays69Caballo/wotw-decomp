# `func_8008EBB8` first source draft — UNVERIFIED

Routine: `func_8008EBB8` at `0x8008EBB8`, inventory span 832 bytes.

Candidate: `research/unverified_candidates.cpp`, function
`DiscResetWorker_UnverifiedDraft` and host `OSDiscResetHostDraft`.

The draft represents the reset-worker sequence: install reset state, initialize
the DVD subsystem and async reset callback, poll for reset completion with a
time-based recovery callback, stop/cancel streamed audio when the disc flag
requires it, read the fixed and variable disc-header regions, and pass the
buffer through reload/cache callbacks.

DVD command blocks, interrupt transitions, low-memory globals, and the reset
and reload helper routines are represented by host callbacks. Their precise
side effects and timeout edge behavior remain uncertain. The source is
explicitly **UNVERIFIED**: it has not been compiled, linked, executed, or
compared against the original, and receives no inventory credit.

The saved inventory snapshot remains at 237 assembly fallbacks. It was not
regenerated for this draft.
