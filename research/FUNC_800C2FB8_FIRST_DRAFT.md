# `func_800C2FB8` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800C2FB8`  
Assembly span: 436 bytes, ending at `0x800C316C`  
Reference: `asm/text_0x800a3b3c.s`

The draft translates the two-part rollover counter, stale stream-object cleanup and pointer-array compaction, then the 64-channel sound snapshot loop. It also preserves the observed calls that react to a decreased channel snapshot and the final manager callback. This appears to be central audio-manager maintenance; exact field names and timestamp meanings are inferred from the raw offsets.

The stale-stream compaction's behavior while deleting multiple entries, the sound object's `+0x1B2/+0x1B4` fields, and the downstream effects of `func_800C4E58`, `func_800C4CF0`, and `func_800C5264` are not established. All global-table accesses and lifecycle assumptions remain unchecked.

**Status: UNVERIFIED.** No routine verifier, compiler, build, emulator, runtime, or inventory generator was run.
