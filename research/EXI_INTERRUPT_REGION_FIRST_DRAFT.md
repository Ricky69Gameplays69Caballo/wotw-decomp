# EXI interrupt callback region first draft

Status: **UNVERIFIED**. This draft covers the saved 944-byte assembly region
from `0x8008FD90` up to (but not including) `EXIInit` at `0x80090140`. No build,
verifier, emulator, or original-code execution was run. It receives no
inventory credit.

The code is in `research/unverified_candidates.cpp` as three address-labeled
entry drafts:

- `EXIInterruptEvent9_UnverifiedDraft`
- `EXIInterruptEvent10_UnverifiedDraft`
- `EXIInterruptEvent11_UnverifiedDraft`

The region exposes EXI channel register and record access, interrupt masking,
and clean-context callback dispatch through
`EXIInterruptRegionHost_Unverified`.

## Drafted paths

- **Event 9 + 3×channel:** masks the EXI control value with `0x7F5`, sets bit
  `0x2`, reads the callback at channel-record offset `0`, and dispatches it in
  the temporary clean context with `(channel, argument)`.
- **Event 10 + 3×channel:** masks the event interrupt, updates the control
  register with bit `0x8`, consumes and clears the callback at record offset
  `4`, optionally copies the immediate data word to the pending buffer and
  clears the low two state bits, then dispatches the callback.
- **Event 11 + 3×channel:** masks the channel interrupt group, reads and clears
  the callback at offset `8` and the record flag at bit `0x8`, then dispatches
  the callback with the callback slot cleared inside the temporary context.

## Caveats

- The inventory groups local assembly entry labels into a single region. These
  drafts are a structural decomposition, not claims that the three entries
  have official SDK names.
- The host's clean-context dispatcher must reproduce the original
  `OSClearContext` / `OSSetCurrentContext` sequence and restore the supplied
  context. The event-11 callback slot is cleared during that context switch.
- Immediate receive copying is written as four bytes from the hardware word
  followed by zero bytes for larger lengths. The code's unrolled transfer and
  signed-length corner cases are not checked against the original execution.
- Interrupt ids outside the expected `9..17` range and malformed channel
  record state have not been assessed.

The saved inventory remains **237 assembly fallbacks** (252,572 bytes).
