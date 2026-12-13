# `func_80025248` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x80025248`  
Assembly span: 752 bytes, ending at `0x80025534`  
Reference: `asm/text_0x8001009c.s`

This draft replaces the placeholder in `research/unverified_candidates.cpp`. The routine iterates two team selectors and two participant child records per team, updates nested child/control objects, writes team/participant flags, refreshes resource-backed widgets, and invokes repeated virtual callbacks followed by a final callback.

The loop bounds, record strides, direct helper calls, resource constants, and callback order were transcribed from the assembly. UI class/field meanings and indirect callback signatures are still inferred.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run. This is a structural first draft and is not claimed to match original behavior.
