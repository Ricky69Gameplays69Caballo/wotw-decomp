# `func_800C2808` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800C2808`  
Assembly span: 468 bytes including the local ARQ completion callback at `0x800C29D0`  
Reference: `asm/text_0x800a3b3c.s`; ARQ call: `asm/ar/arq.s`; cache flush: `asm/text_0x80079644.s`

The draft models the dynamic open/read/close callbacks, 32-byte rounding, up-to-32-KiB streaming chunks, scratch-buffer cache preparation, asynchronous ARQ copies, and completion polling. It is connected conceptually to the `func_800C23C8` resource-loader draft.

Callback signatures and the small-data globals' exact names are inferred from register use. Short reads retry without advancing, matching the visible control-flow shape but potentially looping indefinitely. PPC cache/DMA ordering, ARQ request fields, corner cases for zero and overflowed lengths, and the host I/O callback semantics remain uncertain.

**Status: UNVERIFIED.** No routine verifier, compiler, build, emulator, runtime, or inventory generator was run.
