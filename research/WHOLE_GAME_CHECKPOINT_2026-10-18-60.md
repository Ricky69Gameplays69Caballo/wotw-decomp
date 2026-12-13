# Whole-game decompilation checkpoint — 2026-10-18 environment-query verification

## Work completed

Expanded differential coverage for the existing readable candidate `func_8004AE64` (328 bytes). The new fixtures exercise its cooldown early-out, ignored object states, ignored property types, strict type-5 threshold boundary, scan continuation to a later environment slot, and copied output vector. The candidate matched the original DOL in all seven calls for this function.

The full verification entry point passed: 674 functions and 1,189 calls, including player/environment, frontend, and engine suites. This adds branch-level evidence only; it does not increase the full-game inventory byte count or establish the type-6 helper path, all 50 scan slots, or runtime behavior in the game.

## Current whole-game inventory

Reconciled all 13 inputs. Inventory reports 2,379 routines: 1,126 verified game routines covering 230,472 of 771,668 game-specific bytes (29.87%); 227 candidate/unverified routines (38,628 bytes); 671 assembly fallbacks (491,020 bytes); and 355 SDK/runtime routines (172,972 bytes). The original-source build remains a successful 112-module relocatable object bundle, not a matching DOL. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

No boot/play validation was performed. The baseline manifest and DOL remain unchanged. Whole-game decompilation and original-layout matching remain incomplete.

## Files changed or refreshed

- `tools/verify_player.py`
- `build/research/player-verification.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `build/research/merged-decomp-audit.json`

## Next work

Continue the full-game backlog. For this area, cover the type-6 gate and navigation-box acceptance/rejection in `func_8004AE64`; separately continue `func_8004AFAC` beyond `0x8004B59C`. Do not count path evidence as full-function or byte recovery.

## Evidence

- Player verification status: `passed`; `func_8004AE64`: 7 comparisons.
- Verification script SHA-256: `ff2c167a1a955bd7914f9784f4499aa1ed382dd0b35786504a51e4b4f9cd5708`.
- Reconciliation: 13 inputs checked; 29.8667% verified game-specific bytes.
