# `func_8002195C` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x8002195C`  
Assembly span: 272 bytes, ending at `0x80021A68`  
Reference: `asm/text_0x8001009c.s`

This draft replaces the placeholder in `research/unverified_candidates.cpp`. It checks frontend action IDs 7 and 8 for a participant, resolves that participant's selected slot and a table-driven class byte, and dispatches one of two panel helpers plus a follow-up helper. The other branch starts frontend sound 1.

The slot lookup stride, table lookup, helper call order, audio pointer offset, and sound ID follow the instruction sequence. Action meanings and the table's semantic labels remain unknown.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run. This is a structural first draft and is not claimed to match original behavior.
