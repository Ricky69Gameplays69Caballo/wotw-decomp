# `func_80023F80` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x80023F80`  
Assembly span: 756 bytes, ending at `0x80024270`  
Reference: `asm/text_0x8001009c.s`

This draft replaces the placeholder in `research/unverified_candidates.cpp`. Assembly indicates a two-team/two-participant control-tree update: it updates selector widgets and child controls, writes per-team and per-child state, dispatches repeated virtual callbacks, and refreshes resource-backed controls using frontend resource data and constants.

The draft preserves the observed loop bounds, record strides, direct helper calls, constant addresses, and virtual callback order. Class names and meanings for several fields and callback receivers remain unknown. The callback signatures were inferred from register setup around indirect calls.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run. Treat the body as a structural translation only; it is not claimed to match the original behavior.
