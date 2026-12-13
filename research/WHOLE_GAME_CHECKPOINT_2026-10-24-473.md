# Whole-game checkpoint 473 — Haunted arena event subsystem

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the former 3,836-byte assembly fallback span at `0x8006CD1C` into eight observed entry points: randomized two-actor setup (`func_8006CD1C`), event initialization (`func_8006CE24`), audio wrapper (`func_8006CF38`), event cleanup (`func_8006CF6C`), proximity trigger (`func_8006D044`), main event state/update (`func_8006D150`), render-list construction (`func_8006D9F8`), and an 8-byte null callback (`func_8006DC10`). The boundaries align with function prologues/epilogues and the exported boundary following the span.
- Added first-draft structural notes and inventory markers for all eight in `research/unverified_candidates.cpp`; added address associations in `research/unverified_candidates.ld`; added exact boundary sizes to `tools/build_full_game_inventory.py`.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run. These are first drafts, not verified implementations.

## Inventory snapshot

2,428 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 164 reconstructed-unverified candidates (65,480 bytes) and 278 assembly fallbacks (376,024 bytes).

## Next work

Continue with Lab arena initializer `LoadAndInitialiseData__6CLabSE` at `0x8006FA90` (1,564 bytes).

=== END CURRENT WHOLE-GAME STATUS ===
