# Whole-game checkpoint 465 — Market timed-effect worker first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added a clearly marked, **unverified first draft** for `func_8007195C` at `0x8007195C` (1,280 bytes), the Market arena helper called by `func_800713C0`.
- Static assembly reading indicates five timer-controlled slots. The draft models the camera-relative vector setup, randomized burst initialization, per-frame position updates, phase-specific vector changes, and arena-bound corrections.
- Per-slot field roles, float constants, mode meanings, and some random-vector math remain inferred. The routine has not been compiled or compared against the DOL.
- Added the symbol/address association to `research/unverified_candidates.ld`. The candidate source is not included in a build or verifier link.

## Inventory snapshot

Bookkeeping only: 2,391 total functions, 1,631 verified functions, 318,616 verified total-code bytes, and 298,200 verified game-specific bytes (38.64%). There are 119 unverified candidates (39,656 bytes) and 286 assembly fallbacks (401,848 bytes). The prior one-function / 984-byte discrepancy relative to checkpoint 460 remains unresolved.

No candidate verifier, compiler, original-source build, or runtime was run. Only `tools/build_full_game_inventory.py` was used to refresh bookkeeping.

## Next work

Continue translating remaining game-specific routines into clearly marked first drafts. Preserve the no-verification constraint until a separate user instruction authorizes verification.
