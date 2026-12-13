# Whole-game checkpoint 503 — Hell arena initialization path draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Read the Hell arena block `0x8006DC7C–0x8006DCF4` and drafted its BAD-entry index/byte initialization and four-player sentinel reset as `Func8006DC7C_HellEventDataIndexInit_Draft` in `research/unverified_candidates.cpp`.
- Also translated adjacent path `0x8006DCF8–0x8006DDEC` as `Func8006DCF8_HellEventPlayerCleanupDraft`, including camera control-point removal and conditional player TornadoRelease calls.
- Documented both paths in `research/FUNC_8006DC7C_FIRST_DRAFT.md`. Because these blocks have no independent exported symbols in the inventory, they are recorded as path-level draft work and do not claim whole routines or alter the inventory count.
- Preserved the observed wrapping 8-bit loop counter, entry stride `0x20`, player stride `0x18`, and sentinel `0xC7`; field semantics remain provisional.
- No verifier, compiler, candidate build, emulator, or runtime was run.

## Current inventory snapshot

2,482 cataloged functions; 1,631 verified functions; 258 candidate-source functions; 238 assembly fallbacks. This path helper is not included in those routine counts.

## Next work

Continue recovering additional missing paths and routines from the assembly, explicitly labeling each as an unverified first draft.
