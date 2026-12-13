# `func_800C23C8` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800C23C8`  
Assembly span: 460 bytes, ending at `0x800C2594`  
Reference: `asm/text_0x800a3b3c.s`

The draft follows the enabled/logging gate, object pointer rebasing, path normalization, `.gck` suffix rewrite, 32-entry DVD path cache, resource-allocation failure branch, byte counter update, and final loader call with the six observed arguments. The path/cache and resource-object field meanings are inferred from offsets and call flow. This looks like a frontend resource loader, but its exact class and cache lifetime are not established.

Open details include behavior when the cache is full, the original behavior for path strings without a dot, precise return semantics of the indirect loader, and the logger's variadic ABI. Those and all runtime paths remain unchecked.

**Status: UNVERIFIED.** No routine verifier, compiler, build, emulator, runtime, or inventory generator was run.
