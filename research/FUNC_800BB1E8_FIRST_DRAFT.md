# `func_800BB1E8` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800BB1E8`  
Assembly span: 344 bytes, ending at `0x800BB340`  
Reference: `asm/text_0x800a3b3c.s`

This draft translates the assembly's two callback-driven descriptor walks. The first walk processes records with `0xE8`-byte stride, invokes the supplied callback, marks records through the `+0xE0` sentinel, and retries entries after calling `func_800BB0A0`. The second walk processes `0x20`-byte descriptors and calls the other supplied callback with derived table pointers and selector fields.

The callback prototypes, table types, and semantic names for the records remain provisional. The absolute data address and call target are kept as observed in the assembly.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run.
