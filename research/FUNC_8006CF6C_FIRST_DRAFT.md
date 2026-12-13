# `func_8006CF6C` first draft

**Address:** `0x8006CF6C`  
**Length:** 216 bytes  
**Status:** first-draft C translation; not verified or built.

The cleanup routine marks the event complete (`+0xE4 = 1`), sets the two
actor state bytes at `+0xC48` and `+0x17B0` to 2, removes each non-sentinel
camera control-point ID stored at `+0xC0` and `+0xC1`, and replaces removed
IDs with `0xC7`. If the active-event word at `+0xD8` is nonzero, it clears the
word and calls `StopEvent` with the payload at `+0xDC`.

This draft is in `research/unverified_candidates.cpp`. It follows
`asm/SpecialEvents/SE_Haunted.s`. Service pointer offsets and call targets are
recovered from the assembly; semantic field names and concrete service types
remain unknown. No verifier, compiler, or build was run.
