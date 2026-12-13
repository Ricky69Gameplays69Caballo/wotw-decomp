# Whole-game checkpoint 507 — Scrap arena render dispatcher drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Translated the complete `0x80073F58` Scrap arena render dispatcher (132 B) and the two adjacent constant-zero callbacks at `0x80073FDC` and `0x80073FE4` (8 B each) into explicitly unverified C first drafts.
- Added the linker address entries and split the original 1,452-byte assembly span into four routines using the observed `blr` boundaries. The 1,304-byte renderer at `0x80073A40` remains assembly and is documented as the next Scrap target.
- Added `research/SCRAP_RENDER_DISPATCH_FIRST_DRAFT.md`, including the dispatcher cases and the renderer's observable geometry/transform setup.
- Refreshed inventory bookkeeping only. No routine verifier, compiler, build, emulator, or runtime was run.

## Inventory snapshot

2,488 functions; 1,631 verified; 265 candidate-source routines (188,932 bytes); 237 assembly fallbacks (252,572 bytes). Verified coverage is unchanged.

## Next work

Continue with the Scrap renderer or another remaining game-code assembly block. Preserve first-draft labels and do not verify or build these additions.
