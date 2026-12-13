# `func_800238C0` first draft

**Address:** `0x800238C0`  
**Length:** 208 bytes  
**Status:** first-draft C translation; not verified or built.

This setup routine initializes the child at `object+0x20`, applies helper
state 1 and the same fixed X/Y scale loaded from `0x800F2468`, and sets
`object+0x64` to 1. It copies the float at `0x800F2464` to object offsets
`+0x5C` and `+0x60`, then passes participant-manager byte `+0x56B` to the
child helper. It initializes the sub-control at `object+0x910` with IDs
`0x4A` and `0x4B`, then invokes the callback at object callback-table offsets
`+0x38/+0x3C` once for each child.

The semantic roles of the children and constants remain unknown. Source is in
`research/unverified_candidates.cpp`; no verifier, compiler, or build was
run.
