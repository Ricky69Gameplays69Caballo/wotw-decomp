# EXI probe check first draft

Status: **UNVERIFIED**. Static draft for `func_8008F6E4` at `0x8008F6E4`,
listed in the saved inventory as a 372-byte assembly fallback. No build,
verifier, emulator, or original-code execution was run; this draft receives no
inventory credit.

The draft is `EXIProbeCheck_UnverifiedDraft` in
`research/unverified_candidates.cpp`. It models channel state, EXI control
registers, interrupt state, timebase reads and scratch memory through host
callbacks.

## Assembly-derived behavior

- Channel 2 returns success immediately.
- Other channels run inside an interrupt-disabled region.
- Channel flag `0x10` selects a separate status-bit path.
- In the ordinary path, status bit `0x800` causes a control-register write and
  clears the channel's `+0x20` field and per-channel scratch word at
  `0x800030C0 + channel*4`.
- Status bit `0x1000` enters a time-derived counter path. Assembly computes a
  divisor from the bus clock, calls the 64-bit arithmetic helper twice, adds
  one to the low result, stores the first counter value, and compares the
  unsigned elapsed word with three.
- Missing status bits clear the channel field and scratch value and return
  false. The flag-`0x10` branch also clears these values for its negative
  status combination.
- The previous interrupt state is restored before ordinary return.

## Unresolved details

- The reset-and-counter sequence is subtle: the scratch word is visibly
  cleared before it is read for initialization. The draft follows that ordering
  and may therefore underrepresent asynchronous hardware/interrupt effects.
- The two calls through `func_8007FF50` reach a generic 64-bit arithmetic
  helper; the draft models their apparent division behavior directly. This
  interpretation is not differentially checked.
- The meaning of status bits, channel `+0x20`, and the scratch counter is not
  named here. The function is kept under its address-derived name.

The saved inventory remains **237 assembly fallbacks** (252,572 bytes). The
draft has not been credited.
