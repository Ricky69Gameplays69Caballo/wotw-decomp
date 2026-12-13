# `func_800C2A64` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800C2A64`  
Assembly span: 624 bytes  
Reference: `asm/text_0x800a3b3c.s`

This draft translates the worker's visible state dispatch: open the stream file, schedule a DVD read, wait for the read callback, submit the transfer through ARQ, wait for completion, then continue the next chunk or close the stream and publish its result.

The raw global fields at `0x802597xx` and `0x80259Dxx` are kept as offsets. The roles of several length/address fields, error-state transitions, and whether state 3 or 4 owns the ARQ completion are provisional. The two local callbacks at `0x800C2A34` and `0x800C2A40` are referenced but not drafted here.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run. Do not count this draft as verified decompilation.
