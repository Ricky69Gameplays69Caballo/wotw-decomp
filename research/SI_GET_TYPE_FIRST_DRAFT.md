# SIGetType / SIGetTypeAsync drafts — UNVERIFIED

Static C++ drafts for inventory entries `SIGetType` (`0x80092298`, 452 bytes)
and `SIGetTypeAsync` (`0x8009245C`, 316 bytes) are in
`research/whole_routine_candidates.cpp`.

The synchronous routine reads a cached per-channel type and timestamp, checks
the active polling mask, applies the 50 ms and 75 ms cache thresholds derived
from the bus clock, and queues a type query with `SITransfer` when needed. The
async routine calls the synchronous routine under an outer interrupt lock;
when the status is pending, it inserts a non-duplicate callback into the
channel's four-slot table, otherwise it invokes the callback immediately.

These are **UNVERIFIED** static reconstructions. No build, verifier, Unicorn
execution, or original-game runtime comparison was performed. The inventory
must remain unchanged and both routines must remain uncredited until they are
verified.
