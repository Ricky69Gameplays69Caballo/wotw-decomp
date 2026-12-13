# `func_800C316C` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800C316C`  
Assembly span: 3,448 bytes  
Reference: `asm/text_0x800a3b3c.s`

The source draft models the main flow visible in the assembly: check audio-manager initialization, find or reclaim one of 64 channel rows, resolve primary and optional secondary sound ranges, fill channel and sound records, initialize event playback, and retain the resulting handle in an owner slot.

The function has many opaque audio fields and helper contracts. The draft leaves raw offsets in place and approximates some data lookups, duration conversion, secondary-stream handling, and owner-table insertion. The register-level argument names are also provisional.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run. Do not count this draft as verified decompilation.
