# `func_800C40A0` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800C40A0`  
Assembly span: 384 bytes, ending at `0x800C4220`  
Reference: `asm/text_0x800a3b3c.s`

The draft follows the logging gate, object-to-channel lookup, channel-row active gate, scan through the global audio-object list, channel-state check, sound-object release, state transition from 3 to 2, optional owner-channel release, and final row flag write.

The list scan has no visible bound and the success path resets its separate object index to zero before changing the first list object's flag. This odd behavior is kept as observed. Exact audio-object meanings, ownership semantics, and consequences of the helper calls remain unknown.

**Status: UNVERIFIED.** No routine verifier, compiler, build, emulator, runtime, or inventory generator was run.
