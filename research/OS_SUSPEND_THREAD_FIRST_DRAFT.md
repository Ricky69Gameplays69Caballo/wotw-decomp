# OSSuspendThread first source draft — UNVERIFIED

Routine: `OSSuspendThread` at `0x8008DC50`, inventory span 368 bytes.

Candidate: `research/unverified_candidates.cpp`, function
`OSSuspendThread_UnverifiedDraft` and host `OSSuspendThreadHostDraft`.

The draft represents the assembly's suspend-count increment and the first-
suspension-only state handling: remove a ready thread from the run queue,
convert the active/running state to ready while requesting rescheduling, or
reposition a mutex waiter at priority 32 and propagate priority changes to
owners. It returns the prior suspend count and restores interrupts.

Scheduler queue and priority helpers are host callbacks. The source draft is
explicitly **UNVERIFIED**: it has not been compiled, linked, run, compared with
the original, or credited in the inventory.

The saved inventory snapshot remains at 237 assembly fallbacks. It was not
regenerated for this draft.
