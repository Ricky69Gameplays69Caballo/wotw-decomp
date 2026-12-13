# `func_80024E1C` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x80024E1C`  
Assembly span: 1,068 bytes, ending at `0x80025244`  
Reference: `asm/text_0x8001009c.s`

This draft replaces the placeholder in `research/unverified_candidates.cpp`. Assembly indicates initialization of four embedded layout objects, two teams of two participant controls, resource-backed selection cells, team-level callback records, and four trailing vtable notifications.

The draft follows the observed loop bounds, indexed participant bytes, structure strides, layout setup calls, resource IDs, and callback argument ordering. It uses provisional descriptive pointer names; the control classes and several state fields are not identified.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run. The translation is a structural draft and is not claimed to match the original behavior.
