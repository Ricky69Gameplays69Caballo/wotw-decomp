# `func_800B75B4` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800B75B4`  
Assembly span: 1,384 bytes, ending at `0x800B7B1C`  
Reference: `asm/text_0x800a3b3c.s`

This draft models the routine as a 4x4 matrix inverse. It obtains the determinant through `func_800B74BC`, returns without writing when the determinant lies inside the two assembly-referenced singularity limits, and otherwise writes the transposed cofactor matrix scaled by the reciprocal determinant.

The matrix convention, cofactor ordering, exact threshold comparisons for unordered values, and fused-operation rounding remain provisional. The mathematical summary follows the repeated determinant-of-3x3 patterns in the assembly; the C++ body is not checked against the DOL execution.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run.
