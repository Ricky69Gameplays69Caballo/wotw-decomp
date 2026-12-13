# `func_800BBB18` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800BBB18`  
Assembly span: 436 bytes, ending at `0x800BBCCC`  
Reference: `asm/text_0x800a3b3c.s`

This draft follows the stream reader calls and the nested table writes visible in the assembly. It checks the `0x4D464743` tag, reads a group count and three 16-bit fields per group, locates a `0x18`-byte record in a `0x34`-byte table, allocates `0x0C`-byte entries, then allocates and reads sample/index buffers for each nonempty item.

The semantic names, callback return type, zero-count return-value behavior, table types, and memory ownership remain provisional. Allocations use the already-present `PSR_Malloc` candidate. The behavior has not been checked against the original runtime.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run.
