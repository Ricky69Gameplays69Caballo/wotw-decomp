# `func_800C4928` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800C4928`  
Assembly span: 488 bytes including the local callback at `0x800C4AAC`  
Reference: `asm/text_0x800a3b3c.s`

The draft models initialization of the 64 sound objects and channel rows, state/owner arrays, callback registration, shared stream table, selected channels, and manager counters. It also includes the small callback body in the parent span, which logs the assigned sound and starts its event setup.

Several fields are identified only by offset. The selected channel indices' initialization and bounds, exact meaning of callback mode 1 versus `0x1F`, sound-object setup semantics, and behavior when the two selected indices alias are not established.

**Status: UNVERIFIED.** No routine verifier, compiler, build, emulator, runtime, or inventory generator was run.
