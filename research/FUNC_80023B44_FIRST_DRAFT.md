# `func_80023B44` first draft

**Address:** `0x80023B44`  
**Length:** 1,084 bytes  
**Status:** first-draft C translation; explicitly unverified and unbuilt.

This routine initializes a resource-backed frontend control tree. It runs the
layout helper for four embedded controls, then iterates over two groups and
two repeated participant records in each group. Each child is reset, assigned
the participant selection byte, given paired layout values and scale, and
written into several group-specific arrays. The function then calls the
group-specific callback stored in the object, updates layout/state fields,
dispatches the parent callback for the four embedded controls, and assigns
resource IDs `0x78` and `0x79`.

The user-facing names of the groups, participant records and layout fields are
not known. The translation preserves their numeric offsets and helper order as
read from `asm/text_0x8001009c.s`; the intermediate field mapping is an
assembly-guided first draft. See `research/unverified_candidates.cpp`.

No verifier, compiler, build, emulator, or runtime was run, per instruction.
