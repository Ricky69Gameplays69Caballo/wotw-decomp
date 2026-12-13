# `func_800237DC` first draft

**Address:** `0x800237DC`  
**Length:** 228 bytes  
**Status:** first-draft C translation; not verified or built.

The routine initializes the frontend object, initializes its child at `+0x20`,
and updates four participant-manager bytes: `+0x563 = 1`, `+0x57A = 1`,
`+0x560 = 0`, and `+0x577 = 1`. It reads the selection byte at `+0x56B`; values
8 or 9 cause the child helper to receive zero and the global selection byte to
be cleared, while other values are passed through. It clears object word
`+0x18`, invokes the callback table entry at `+0x50/+0x54` with the child and
zero, then clears words `+0xA9C` and `+0xAA0`.

Names for these global state bytes and the component role are still unknown.
The source is in `research/unverified_candidates.cpp`. No verifier, compiler,
or build was run.
