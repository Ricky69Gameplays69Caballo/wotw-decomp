# Whole-game checkpoint 472 — Cabin event-character renderer

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Recovered the visible structure of `func_8006C5A8` (1,564 bytes) from `asm/SpecialEvents/SE_Cabin.s`: event-state gate; two active-record slots; per-character matrix selection and scale; transformed authored origin; animation-frame interpolation bookkeeping; joint calculation; two directional-light setup calls; skinned-character submission; and a player visibility-byte update.
- Added a clearly marked structural draft and inventory marker to `research/unverified_candidates.cpp`, plus its address association in `research/unverified_candidates.ld`. This is documentation-level pseudocode, deliberately not a runnable translation; record/frame layouts and shadow paths still need recovery.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,420 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 156 reconstructed-unverified candidates (61,664 bytes) and 278 assembly fallbacks (379,840 bytes).

## Next work

Continue with Haunted arena routine `func_8006CD1C` at `0x8006CD1C` (3,836 bytes), keeping any first draft explicitly unverified.

=== END CURRENT WHOLE-GAME STATUS ===
