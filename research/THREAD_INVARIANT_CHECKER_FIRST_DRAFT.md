# `func_8008E04C` first source draft — UNVERIFIED

Routine: `func_8008E04C` at `0x8008E04C`, inventory span 1,872 bytes.

Candidate: `research/unverified_candidates.cpp`, function
`OSCheckThreads_UnverifiedDraft` and host `OSCheckThreadsHostDraft`.

The draft represents the diagnostic walk over all 32 ready queues and the
global thread list. It checks queue bitmap/head/tail consistency, bidirectional
thread links, stack guard words, priority and suspend-count bounds, queue
membership, effective priority, and state-specific invariants for ready,
running, waiting, and exited threads. Reports and panic handling, plus three
called helper predicates, remain host callbacks.

The helper names and exact panic recovery behavior are not independently
recovered here. The C++ is explicitly **UNVERIFIED**, has no inventory credit,
and has not been compiled, linked, executed, or compared with the original.

The saved inventory snapshot remains at 237 assembly fallbacks. It was not
regenerated for this draft.
