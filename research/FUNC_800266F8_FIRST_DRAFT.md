# `func_800266F8` first draft

**Address:** `0x800266F8`  
**Length:** 540 bytes  
**Status:** first-draft C translation; not verified or built.

The routine chooses one of two resource/table pairs from participant-manager
offsets based on global flag `0x801A5BFC`, resets the round tick counter, and
initializes the embedded child at object `+0x20`. It resolves three geometry
IDs using names at `0x800F2514`, `0x800F251C`, and `0x800F2524`. It then walks
the two resource tables (entry stride `0x20`), stores entry values into the
object's indexed arrays, and calls `func_800AE684` or `func_800AE6F4` for each
entry. Finally it clears several local state fields and sets alpha `0x7F` on
the two geometry slots selected by the resolved IDs.

Table roles and geometry names are not semantically identified here. The
translation preserves the assembly's branch, offsets, helper calls and loop
strides. No verifier, compiler, build, emulator, or runtime was run.
