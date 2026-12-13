# SI interrupt region first draft

Status: **UNVERIFIED**. This is a static source draft for the saved assembly
fallback `func_80090F04` at `0x80090F04`, 1,600 bytes through `0x80091543`.
No build, verifier, emulator, or original-code execution was run. It receives no
inventory credit. The saved inventory remains at **237 assembly fallbacks**.

Candidate source: `research/whole_routine_candidates.cpp`:

- `func_80090F04` drafts the SI completion-side read/copy and status update.
- `SIInterruptHandler_UnverifiedDraft` models the local interrupt entry at
  `0x80091200`, installed by `SIInit` at `0x80091800`.

## Static control-flow reading

`func_80090F04` sets the SI control interrupt-enable bit and clears its low
acknowledge bit. If the global current channel at `0x80185D2C` is `-1`, it
returns the current SI error word. Otherwise it timestamps the channel, copies
whole words from SI input registers starting at `0xCC006480` into the buffer
described by `0x80185D34..0x80185D38`, then unpacks a 1–3 byte tail in big-endian
order. It examines the channel's status nibble, records the completion time on
the no-error path, updates the per-channel error code on the error path, clears
the current-channel word, and returns the resulting status.

The local handler at `0x80091200` checks the SI interrupt status, invokes the
completion routine, clears and invokes a deferred callback if present, scans
four 32-byte SI records for expired transfer deadlines, calls
`func_80091850`, and cancels an alarm when that routine reports completion. It
then masks the SI error register, may schedule a polling transfer, samples four
channel states against the VI line, checks a pending scanline window, clears
pending bookkeeping, and invokes up to four callbacks with the exception
context arguments.

## Unverified assumptions and open details

- `__OSGetSystemTime` is called as a 64-bit-returning function at `0x8008E868`;
  the high/low word ordering is inferred from the PowerPC return registers.
- SI MMIO `0xCC006434`/`0xCC006438`, current channel `0x80185D2C`, transfer
  buffer/length words at `0x80185D34..0x80185D38`, channel records at
  `0x801EE1E0`, and callback state at `0x80185D3C` are identified from the
  instruction operands. Their higher-level names are not asserted.
- The call target resolves statically to `VIGetCurrentLine` at `0x80098A08` in
  `asm/vi/vi.s`; this confirms the symbol address only, not runtime behavior.
- The `SITransfer` dispatch passes a placeholder zero for the incoming `r6`
  value. The inspected block does not establish that register's source across
  preceding calls; its call arguments are therefore not claimed recovered.
- The packed SI status nibble interpretation, branch-specific error value,
  completion-timestamp meaning, and pending scanline-window units are inferred
  from shifts, masks and table strides, not names or differential behavior.
- The handler's branch and callback sequence is transcribed as a readable
  draft, not instruction-equivalent code. In particular, interrupt timing,
  alarm races, volatile ordering, and error-mask corner cases remain unknown.

The next saved assembly fallback by address is `SIRegisterPollingHandler` at
`0x800915DC` (204 bytes). Do not change the saved inventory until a later
explicit verification workflow establishes credit.
