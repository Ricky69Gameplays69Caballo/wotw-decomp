# SIGetResponse first draft — UNVERIFIED

Target: `SIGetResponse`, address `0x80091D44`, assembly span 336 bytes in
`asm/text_0x80079644.s`.

The routine takes a channel and an output pointer. It disables interrupts,
calls the existing verified `SIGetStatus`, and checks bit `0x20` in the
returned channel status. If set, it snapshots the channel's two response
registers (`0xCC006404 + channel*0xC` and `+8`) into the channel's 32-byte SI
record at offsets `0x1C0` and `0x1C4`, then marks the response-pending word at
record offset `0x1B0`. It consumes and clears that pending word on every call.
When pending was nonzero, it copies the saved two-word response to the caller
and returns the consumed value; otherwise it leaves the caller buffer alone
and returns zero. The outer interrupt state is restored before return.

The draft is in `research/whole_routine_candidates.cpp`, under an explicit
`UNVERIFIED` label. It has **not** been compiled, run, or compared with the DOL.
The channel-validity assumptions and exact behavior for a null output pointer
remain unchecked. Do not credit this routine in the inventory until it passes
the project's differential verifier.
