# `func_8006D044` first draft

**Address:** `0x8006D044`  
**Length:** 268 bytes  
**Status:** first-draft C translation; not verified or built.

The routine examines two actor records at event offsets `0xEC` and
`0xEC + 0xB68`. For each actor in state 1, it uses the query's byte at `+0`
minus one to select a latch byte in the actor record. If that latch is clear,
it compares squared distance from the query position (`+8`, `+0xC`, `+0x10`)
to actor coordinates (`+0xB3C`, `+0xB40`, `+0xB44`). The strict radius is the
query float at `+4` plus the constant at `0x800F6040`. On entry into that
radius, it requests a random value with arguments `(1, 0)`, calls
`func_8006C540(actorIndex, randomLowByte)`, and sets the selected latch to the
low byte of twice the word at `0x800FC960`. It returns 1 if either actor was
triggered, otherwise 0.

The C translation is in `research/unverified_candidates.cpp`. The query
structure is represented by raw offsets because its source type is unknown.
Ordinary C floating-point expressions may not preserve the original PowerPC
fused multiply-add behavior. No verifier, compiler, or build was run.
