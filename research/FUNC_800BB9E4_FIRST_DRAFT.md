# `func_800BB9E4` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800BB9E4`  
Assembly span: 580 bytes, ending at `0x800BBB18`  
Reference: `asm/text_0x800a3b3c.s`

This draft follows the linked target list at actor offset `+0x2E`, the weight table at `+0x44`, the sparse vertex indices, and the three-component interpolation loop. Each selected morph target updates indexed vertices in a packed 6-byte-per-point buffer. The base pose comes from the final database target for the first chain slot, then from the current output buffer for subsequent slots.

The interpretation of GQR5's packed signed-16 load/store scale, its rounding and saturation, and the resource structure names are not settled. The source-level integer conversion is only a provisional translation. The null handling is also a defensive draft choice, not yet established from the original.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run.
