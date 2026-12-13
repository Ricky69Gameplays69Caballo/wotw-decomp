# `func_80021E58` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x80021E58`  
Assembly span: 476 bytes, ending at `0x80022030`  
Reference: `asm/text_0x8001009c.s`

This draft replaces the placeholder in `research/unverified_candidates.cpp`. It initializes/queries the participant service, checks four participant input slots for actions 6, 5, 2, and 1, dispatches two widget vtable methods, and maps the active child pointer to a return code. The action semantics remain unnamed.

The input IDs, method offsets, sound IDs, child addresses, and return-code mapping follow the assembly. The service contracts and state meanings are still inferred.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run.
