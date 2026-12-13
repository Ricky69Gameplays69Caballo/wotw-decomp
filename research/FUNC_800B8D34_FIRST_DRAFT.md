# `func_800B8D34` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800B8D34`  
Assembly span: 464 bytes, ending at `0x800B8F04`  
Reference: `asm/text_0x800a3b3c.s`

This draft composes the input 3x4 transform with the global scene matrix at `0x801F7A8C`, writes the 3x4 result to `0x801F7A28`, then calls `GXLoadPosMtxImm` and `GXSetCurrentMtx` with index zero. The multiplication order, matrix strides, global addresses, and calls were translated from the instruction sequence. Exact floating-point fused-operation rounding and service-side effects remain unchecked.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run.
