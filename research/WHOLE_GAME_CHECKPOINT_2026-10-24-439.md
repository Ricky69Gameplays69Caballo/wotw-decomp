# Whole-game checkpoint 439 — first draft of mesh-effect creation

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added a readable **first draft** for `func_800BAAF8` (864 bytes) to `research/unverified_candidates.cpp`. It reconstructs the free-effect capacity check, optional matching geometry-pool search, record fields, 4x4 transform copy and scale, reusable-cell selection/copy, and optional parallel payload copy from the PowerPC assembly.
- Corrected the existing `func_800BAAA4` draft's input signature to its eight incoming GPR arguments. The wrapper inserts a zero and forwards the eighth value as the downstream stack argument.
- The candidate file's header and inventory mark these bodies `RECONSTRUCTED_UNVERIFIED`. No behavioral verifier, compiler, or original-source build was run for this work. Only `tools/build_full_game_inventory.py` was run to refresh the inventory; it does not execute the candidates.
- Inspection found `func_800BAF00` and `func_800BAE78` already recovered in `research/engine_candidates.cpp` and verified by the existing engine suite. No duplicate drafts were retained.

## Current inventory

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 / 2,387 verified functions, 319,600 verified game-code bytes (38.77%), 88 unverified candidates (19,812 bytes), and 312 assembly fallbacks (420,708 bytes). Verified totals did not change. The overall build remains nonmatching and incomplete.

## First-draft limits / next work

The `func_800BAAF8` draft's friendly field names and relationships are interpretations of offsets, not recovered original C++ declarations. Pool boundaries, malformed data, memory overlap, exact float behavior and calling-convention details are untested. Its geometry-copy helper uses the DOL's memcpy entry point and remains an unresolved integration dependency until checked. Do not use this candidate as verified game code.

Next, inspect the original callers that supply the eight arguments and trace the candidate's downstream `func_800BA8A4` creation path. Use the original code and update this draft as needed; keep its status unverified unless a later task authorizes verification.
