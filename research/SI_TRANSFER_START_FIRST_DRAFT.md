# SI transfer-start first draft — UNVERIFIED

Target: unnamed routine at `0x80091850`, assembly span 524 bytes in
`asm/text_0x80079644.s`.

The six arguments appear to be channel, transmit buffer, transmit length,
receive buffer, receive length, and callback. The routine disables interrupts
and rejects a request if the global active-channel word at `0x80185D2C` is not
`0xFFFFFFFF`. Otherwise it clears the channel's error nibble, records the
active channel/callback/receive arguments, copies the rounded-up transmit
words to the SI output registers beginning at `0xCC006480`, composes the
status/control word at `0xCC006434`, restores interrupts and returns 1.

The candidate is in `research/whole_routine_candidates.cpp` and is explicitly
marked **UNVERIFIED**. The exact semantics of the low command bits, unusual
lengths, invalid channel indices, and hardware-register side effects have not
been checked. No build, execution, or differential comparison was run.
