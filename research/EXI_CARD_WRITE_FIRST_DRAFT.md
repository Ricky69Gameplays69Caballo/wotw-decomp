# EXI card writer first draft

Status: **UNVERIFIED**. Static draft for `func_80090C8C` at `0x80090C8C`,
listed in the saved inventory as a 540-byte assembly fallback. No build,
verifier, emulator, or original-code execution was run. This draft receives no
inventory credit.

The candidate is `EXICardWrite_UnverifiedDraft` in
`research/unverified_candidates.cpp`. It routes global memory, guest-buffer
access, interrupt state, EXI locking/select, immediate transfers, status polls,
and deselect through `EXICardWriteHost_Unverified` callbacks.

## Recovered outline

- Requires the global device-signature expression
  `value + 0x5A010000 == 0x5A`; otherwise returns 2.
- Disables interrupts and attempts the EXI channel/device lock. A failed lock
  restores interrupts and returns 0.
- Rewrites every LF byte in the caller's guest buffer to CR in place.
- Repeatedly selects the card, sends the `0x20010000` readiness command, polls
  status, reads the response byte, deselects, and derives an available-space
  count as `16 - response_byte`.
- Returns error 3 after a select failure or a negative derived count. The
  assembly retries readiness when available space is below 12 and less than
  the remaining input size.
- Selects again, sends `0xA0010000`, then transfers input chunks of up to four
  bytes while polling status after each chunk. It retries a later outer pass
  when the remaining availability is below four and smaller than the pending
  input length.
- Unlocks and restores interrupts on the normal completion/error path.

## Unverified assumptions

- The memory-card protocol interpretation and response-byte meaning are
  inferred from command words and control flow; they have not been checked
  against original runtime behavior or device traces.
- `transfer_local` is expected to mutate the command byte buffer with received
  bytes, and `transfer_guest` models the guest buffer passed directly by the
  assembly. Transfer-mode direction and timing remain unverified.
- The assembly does not inspect most transfer/status/deselect return values;
  the draft likewise ignores them. Lock-failure return 0 and the signature
  error 2 are preserved as observed control flow.
- The retry loops have no explicit host timeout because the original routine
  has none in the inspected path.

The saved inventory remains **237 assembly fallbacks** (252,572 bytes).
