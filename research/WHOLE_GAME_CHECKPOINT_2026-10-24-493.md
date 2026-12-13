# Whole-game checkpoint 493 — participant menu layout and confirm handling

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified first-draft description for `func_800204AC` (`0x800204AC`, 1,228 bytes), which maps selector values to signed two-axis steps and updates per-participant layout coordinates based on the active embedded panel group.
- Added an explicitly unverified first-draft description for `func_80020978` (`0x80020978`, 572 bytes), which dispatches participant confirm/selection handling to panel-specific routines and conditionally plays frontend sound `0x13`.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,452 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 215 unverified candidates (124,760 bytes); 251 assembly fallbacks (316,744 bytes).

## Next work

Continue address-order recovery with `func_80020BB4` (`0x80020BB4`, 1,160 bytes), currently the next substantive assembly fallback in `asm/text_0x8001009c.s`. Preserve the no-verification constraint.
