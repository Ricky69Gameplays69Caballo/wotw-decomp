# `func_80023314` first draft

**Address:** `0x80023314`  
**Length:** 96 bytes  
**Status:** first-draft C translation; not verified or built.

The function reads the word at absolute address `0x801A5BF4`. If nonzero, it
applies child resource `0x15` at object `+0xAC` and stores 1 at object
`+0x138`. If zero, it applies resource `0x16` and stores the low byte of the
global word (zero) at `+0x138`.

The global word's role is unknown. Source is in `research/unverified_candidates.cpp`;
no verifier, compiler, or build was run.
