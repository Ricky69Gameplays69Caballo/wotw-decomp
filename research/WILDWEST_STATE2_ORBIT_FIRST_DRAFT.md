# Wild West state-2 orbit interpolation — unverified first draft

This is an explicitly **UNVERIFIED** source recovery fragment for
`func_80077ED4`, translated from PowerPC addresses `0x8007805C–0x8007822C`.
It covers the four piecewise interpolation branches that write the event
object's orbit position fields at `+0xC4C` and `+0xC48`.

The branches use phase ranges `0..0x23`, `0x24..0x45`, `0x46..0x6B`, and
`0x6C..0x9F`. Their scalar constants are loaded from the original DOL's
`0x800F68E8–0x800F6934` data region. The draft preserves the observed
multiply/divide/add/subtract ordering at a source level; host floating-point
results have not been compared with the PowerPC routine.

The code was added to the existing UNVERIFIED partial draft in
`research/unverified_candidates.cpp`, inside the state-2 branch and before its
three associated-actor updates. This does not make `func_80077ED4` a complete
routine: player acquisition, force calculation, release-vector selection and
the remaining tail are still missing. It receives no whole-routine inventory
credit and does not change the assembly-fallback count.

No build, test, verifier, original-code execution, or inventory regeneration
was run for this draft, as requested.
