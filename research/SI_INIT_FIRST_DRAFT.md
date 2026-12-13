# SI initialization first draft

Status: **UNVERIFIED**. Static draft for `SIInit` at `0x8009179C`, listed in
the saved inventory as a 180-byte assembly fallback. No build, verifier,
emulator, or original-code execution was run. It receives no inventory credit.

Candidate source is `SIInit` in `research/whole_routine_candidates.cpp`.

## Reconstructed sequence

- Calls `OSRegisterVersion` with the version pointer at `0x80259538`.
- Initializes the first word of each of four 0x20-byte SI channel records at
  `0x801EE1E0` to `-1`.
- Clears `0x80185D30`.
- Calls `SISetSamplingRate(0)`.
- Spins until bit 0 of SI status at `0xCC006434` clears, then writes
  `0x80000000` to acknowledge the status.
- Installs the interrupt handler at `0x80091200` for interrupt `0x14`, unmasks
  bit `0x800`, then invokes `SIGetType` for channels 0 through 3.

## Unverified limits

- Function signatures and all indirect side effects are inferred from the
  visible register setup and call sites, not tested.
- The status polling loop has no timeout in the observed assembly; the draft
  preserves that potentially unbounded wait.
- The identity/meaning of the 0x20-byte channel records and the interaction of
  `SISetSamplingRate` with interrupt setup are not established here.

The saved inventory remains at **237 assembly fallbacks**. The next fallback by
address is `func_80091850` at `0x80091850` (524 bytes).
