# EXI status poll first draft

Status: **UNVERIFIED**. Static draft for `func_8008F3D4` at `0x8008F3D4`,
listed as a 588-byte assembly fallback in the saved inventory. No build,
verifier, emulator, or original-code execution was run. The draft receives no
inventory credit.

The candidate is `EXIStatusPoll_UnverifiedDraft` in
`research/unverified_candidates.cpp`. It models MMIO/RAM access, interrupt
control, DI configuration, and console type through explicit host callbacks.

## Assembly-derived control flow

- Poll EXI status register bit 0. If it remains set while the channel record's
  initialized bit (`0x4`) is set, the original loops and polls again.
- Once hardware status bit 0 clears, disable interrupts and inspect the
  channel record. If its initialized bit is clear, restore interrupts and
  exit with the current result.
- When either low channel flag is set and bit 1 is set, copy the immediate data
  register into the channel's buffer for its recorded length. Then clear the
  low two channel flags.
- Check the DI config sentinel, console-type high nibble, transfer length,
  EXI control bits, one of three data signatures, and the halfword at
  `0x800030E6`; the matched path sets the return value to one.
- Restore the prior interrupt state before returning.

## Open uncertainty

The byte-copy assembly is a hand-unrolled sequence that writes eight bytes per
unrolled group from one 32-bit register value. This draft expresses the apparent
four data bytes followed by zero-filled positions in a simple loop. Real call
sites usually request at most four immediate bytes, but longer receive lengths
and unusual hardware states remain unverified. The original has an unbounded
poll loop when the hardware status and initialized flag remain set; the draft
preserves that loop through repeated host reads.

The inventory snapshot remains **237 assembly fallbacks** (252,572 bytes).
