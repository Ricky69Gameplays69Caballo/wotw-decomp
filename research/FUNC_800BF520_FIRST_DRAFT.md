# `func_800BF520` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800BF520`  
Assembly span: 520 bytes  
Reference: `asm/text_0x800a3b3c.s`

The draft models the resource-open flow: invoke a size callback, reject missing/empty resources, select a free entry in the 128-slot global table, allocate the control object and aligned buffer, initialize its name/state fields, then run the follow-up open operation.

The roles of the function-pointer arguments and global callback, the fallback conditions, the exact control object layout, and the lifetime/ownership rules for the allocated buffer are inferred from register use and offsets. The original includes indirect calls and formatted error branches that still need fuller reconstruction.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run. Do not count this draft as verified decompilation.
