# EXI immediate worker first draft

Status: **UNVERIFIED**. Static draft for `EXIImmEx` at `0x8008F248`, whose
saved inventory span is 160 bytes. No build, verifier, emulator, or original
code execution was run. This routine remains an assembly fallback in the saved
inventory until a future verified reconciliation.

The draft is `EXIImmExWorker_UnverifiedDraft` in
`research/unverified_candidates.cpp`. Its host interface exposes the lower
immediate transfer and status poll so no GameCube address is dereferenced.

## Assembly-derived flow

- Save channel, buffer, byte count, and mode.
- While the remaining count is nonzero, choose `min(remaining, 4)` bytes.
- Call `func_8008EFEC(channel, buffer, chunk, mode, 0)`.
- If the transfer returns zero, return zero immediately.
- Poll `func_8008F3D4(channel)`; if it returns zero, return zero immediately.
- Advance the buffer and reduce the remaining length by the chunk size.
- Return one when all chunks complete. Zero length reaches this success return
  without issuing a transfer or status poll.

## Limitations

- This worker's own behavior and the callback boundary have not been run
  against the PowerPC routine. Signed-comparison edge cases for unusually large
  lengths are not established by ordinary EXI call patterns.
- `func_8008EFEC` is itself represented by a separate **UNVERIFIED** draft;
  this does not establish the correctness of that dependency.
- The inventory snapshot is intentionally unchanged and still reports 237
  assembly fallbacks (252,572 bytes).
