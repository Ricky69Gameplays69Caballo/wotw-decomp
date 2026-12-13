# `ReadArrayUnlock` first-draft reconstruction

Target: `0x800A27C8`, 324 bytes, in the GameCube EXI/card support code for
GTJE5L revision 0.

## Assembly-derived behavior

- Selects EXI channel `channel`, device 0, frequency 4. A zero result returns
  `-3` immediately without attempting deselect.
- Builds a zero-initialized five-byte command beginning with `0x52`. The
  address is aligned down to `0x1000`; the `address_format` argument selects
  either a packed 19-bit page encoding or the two high bytes of the address.
- Sends the five-byte command, then performs two more EXI transfers. The
  second transfer uses a per-channel card-block staging pointer at `+0x80`
  (offset by `0x200`) and transfer length at `+0x14`; the final transfer uses
  the caller's buffer and length.
- It attempts all transfers and deselect after a successful select. Any zero
  return among those four operations produces `-3`; otherwise it returns 0.

## Draft caveats

The candidate is in `research/unverified_candidates.cpp`, registered in
`research/unverified_candidates.ld`. The direction arguments are kept as the
literal assembly values `1, 1, 0`; the function's name and deeper EXI protocol
meaning are not confirmed. The low-level `EXIImmEx` return convention and
edge cases for the address encoding need review. No verifier, compiler,
candidate build, emulator, or runtime was run.
