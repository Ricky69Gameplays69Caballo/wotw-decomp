# `func_80026F14` first draft

**Address:** `0x80026F14`  
**Length:** 488 bytes  
**Status:** first-draft C translation; not verified or built.

This initializer creates frontend child resources `0xD9`, `0xDA`, and `0xDB`
at object offsets `+0x140`, `+0x20`, and `+0xB0`. It writes the associated
layout floats and state words, applies the shared layout pointer at
`0x80173E38`, toggles/enables child resources, and invokes the callback-table
entries at `+0x38/+0x3C`. The `0xDA` child gets resource `0x62` and initial
byte `+0xAC = 3`. A separate setup call initializes the `+0x1CC` child using
IDs `0x4A` and `0x4B`; the final callback at `+0x50/+0x54` receives the `+0x20`
child and a zero third argument.

The child roles and meanings of the layout constants remain unidentified.
The translation is in `research/unverified_candidates.cpp`. No verifier,
compiler, or build was run.
