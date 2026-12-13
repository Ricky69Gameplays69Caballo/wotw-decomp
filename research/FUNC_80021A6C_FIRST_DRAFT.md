# `func_80021A6C` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x80021A6C`  
Assembly span: 1,004 bytes, ending at `0x80021E54`  
Reference: `asm/text_0x8001009c.s`

This draft translates a frontend selector-control constructor. It initializes a primary control, several embedded selector widgets, layout positions, callback dispatch through vtable offsets, and row notifications. The resource IDs, field offsets, and observed callback arguments follow the assembly; the higher-level meanings of the controls and fields remain provisional.

The global fade constant was corrected to `0x800F23E4` after checking the `lis r29, 0x800F` / `lfs ..., 0x23E4(r29)` sequence in the assembly.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run.
