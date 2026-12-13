# EXIImmEx first draft

Status: **UNVERIFIED**. This draft was added from static reading of the assembly
at `0x8008EFEC` (`func_8008EFEC`, 604-byte inventory span). No build, verifier,
emulator, or original-code execution was run. It has no inventory credit.

The draft is in `research/unverified_candidates.cpp` as
`EXIImmEx_UnverifiedDraft` with a host callback interface in
`EXIImmExHost_Unverified`.

## Drafted behavior

- Forms the EXI channel record at `0x801EE120 + channel * 64` and disables
  interrupts before inspecting it.
- Rejects the transfer if either low busy bit is set or the initialized bit
  (`0x4`) is clear, restoring the prior interrupt state on this path.
- Stores the completion callback, invokes the channel interrupt initializer
  and unmasks the channel interrupt when a callback is present, then sets the
  channel busy flag.
- For mode 0, packs up to the first four bytes from the supplied buffer into
  the immediate-data register at `0xCC006810 + channel * 0x14`.
- Writes the buffer address and transfer length to the channel record; mode 1
  writes a zero DMA length.
- Builds the EXI command from mode and `(byte_count - 1)`, writes it at
  `0xCC00680C + channel * 0x14`, restores interrupts, and returns success.

## Unresolved points

- The source routine's behavior for invalid channel ids, zero byte counts,
  null callbacks, and buffer lengths beyond the immediate word has not been
  checked against the original execution. The draft preserves the obvious
  unsigned command arithmetic, but its host callbacks do not model PPC MMIO
  side effects automatically.
- The exact interaction between the callback initializer and channel flags
  is modeled by rereading flags after the callback, following the assembly's
  second load. This remains an unverified interpretation.
- The 604-byte inventory span includes the whole routine and local control
  flow; no function-size reconciliation was performed.

Saved inventory remains **237 assembly fallbacks** (252,572 bytes). This draft
is not counted until a future verification and inventory reconciliation.
