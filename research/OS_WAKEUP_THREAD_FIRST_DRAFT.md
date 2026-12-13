# OSWakeupThread first source draft — UNVERIFIED

Routine: `OSWakeupThread` at `0x8008DEAC`, inventory span 260 bytes.

Candidate: `research/unverified_candidates.cpp`, function
`OSWakeupThread_UnverifiedDraft` and host `OSWakeupThreadHostDraft`.

The draft drains the supplied wait queue, removes each thread from that queue,
marks it ready, and enqueues only threads whose suspend count is not positive.
Ready threads are appended to their effective-priority run queues; the matching
ready bitmap and reschedule-pending flag are updated. It then selects a thread
if scheduling is pending and restores interrupts.

Memory and scheduler operations are host callbacks. This is explicitly
**UNVERIFIED**; it has not been compiled, linked, executed, compared against the
original, or credited in the inventory.

The saved inventory snapshot remains at 237 assembly fallbacks. It was not
regenerated for this draft.
