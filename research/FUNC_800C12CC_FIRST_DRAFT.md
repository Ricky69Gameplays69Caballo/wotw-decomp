# `func_800C12CC` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800C12CC`  
Assembly span: 436 bytes, ending at `0x800C1480`  
Reference: `asm/text_0x800a3b3c.s`

The draft follows the routine's observed gates, frontend record stores, table/index bounds check, indexed `0xC8`-byte record lookup, ratio conversion, fused multiply-subtract remainder, and zero-result callback. The routine appears to update frontend progress/selection state, but the precise meaning of its globals and the selected record is not established.

The machine code constructs floating-point values from integer words using the `0x4330`/`0x800F9290` conversion idiom and uses `0x800F9298` as a branch boundary. The draft uses ordinary C++ conversions and an explicit `std::fma` for the fused remainder. Exact PPC conversion behavior, unordered comparisons, edge cases, and the meaning of the threshold remain uncertain. The two `func_800C03A8` calls are represented as their observed logging calls; the unused register move and the overwritten selected-record word are documented in the source.

**Status: UNVERIFIED.** No routine verifier, compiler, build, emulator, runtime, or inventory generator was run.
