# Whole-game checkpoint 451 — player effect update first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `UpdateEffects__4Csfx` at `0x800556EC` (2,116 bytes) in `research/unverified_candidates.cpp`. It models the per-player effect timers and phase triggers, light updates, several effect spawns, the periodic random effect, the game-state-7 geometry rotation, and the final effect-list pass.
- Added `UpdateEffects__4Csfx = 0x800556EC` to `research/unverified_candidates.ld` as an inventory-only symbol/address association. This file is not included in a build or verifier link.
- The routine still calls original DOL entries for the large `CreateEffect` implementation. Several resource and vector fields remain literal offsets; effect payload and floating-point details are provisional.

## Inventory snapshot

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 verified functions out of 2,387, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77% of game code), 103 unverified candidates (27,760 bytes), and 297 assembly fallbacks (412,760 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. This draft earns no verified credit; its field interpretations and effect arguments remain unconfirmed. The full rebuild remains incomplete and nonmatching.

## Next work

Continue converting remaining assembly fallbacks into explicitly labeled first drafts, especially the environment/terrain and arena-event code. Keep complex callees clearly marked when they remain assembly-backed; do not run candidate verification or builds until requested.
