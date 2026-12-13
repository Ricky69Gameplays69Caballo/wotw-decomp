# Whole-game checkpoint 506 — split Hell arena routine span

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Used the four `blr`-delimited bodies in `asm/SpecialEvents/SE_Hell.s` to split the old `0x8006DC18–0x8006E170` 1,368-byte inventory span into four routines: loader `0x8006DC18` (100 B), index init `0x8006DC7C` (124 B), player cleanup `0x8006DCF8` (248 B), and update `0x8006DDF0` (896 B).
- Renamed the matching first-draft C bodies in `research/unverified_candidates.cpp`, registered their addresses in `research/unverified_candidates.ld`, and added the exact local-body sizes to `NON_GLOBAL_FUNCTION_SIZES` in `tools/build_full_game_inventory.py`.
- Refreshed inventory bookkeeping only. The four routines are `RECONSTRUCTED_UNVERIFIED`; this split does not represent behavioral verification. No routine verifier, compiler, source build, emulator, or runtime was run.

## Inventory snapshot

2,485 functions; 1,631 verified; 262 unverified candidate-source routines (188,784 bytes); 237 assembly fallbacks (252,720 bytes). The verified function count and verified byte coverage are unchanged.

## Next work

Continue decompiling remaining assembly fallbacks as first drafts. Keep the new Hell routines unverified until the user authorizes verification.
