# Whole-game checkpoint 479 — application state processing

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified structural first draft for `APP_Process__Fv` at `0x8000D8D4` (6,204 bytes). The control-flow map records frame housekeeping and the top-level application-state dispatch, including load/setup transitions, frontend/audio initialization, gameplay setup and progression, pause/resume handling, teardown/reset paths, and the shared fade-processing tail.
- Registered the routine in the candidate address map. This source entry is a documentation marker/placeholder, not an executable translation. State enums and many structure/global field meanings remain unresolved.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,437 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 182 unverified candidates (82,068 bytes); 269 assembly fallbacks (359,436 bytes).

## Next work

Continue address-order recovery with `func_8000F520` (`0x8000F520`, 1,812 bytes), the next non-padding assembly fallback. Preserve the no-verification constraint.
