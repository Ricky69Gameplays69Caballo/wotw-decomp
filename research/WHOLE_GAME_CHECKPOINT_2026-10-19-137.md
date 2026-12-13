# Whole-game decompilation checkpoint — CEnvironment state-3 subtype-2 fallback

## Recovery increment

Added `Func80031FBCState3Subtype2EmptyListPath` to `research/environment_process_paths.cpp`. It covers the full 50-slot loop when the global scan-entry count at `game+0x2D874` is zero and exactly one object is state 3/subtype 2. With owner type 8, the path waits without advancing the timer. Other owner values increment the timer and add the constant `6.0` to the object float; when the wrapped `10 * interval` threshold is reached, the object enters state 9 and its subtype counter becomes zero.

`tools/verify_environment_state3_subtype2_empty_list.py` passes 1,060 pristine-DOL full-routine cases across every object slot, owner types 0/7/8/255, timer and interval boundaries, and deterministic randomized cases. It compares the complete environment allocation, `r14-r31`, `f25-f31`, and stack pointer. Nonempty player scans and their target selection remain outside this path claim.

The earlier seven state paths remain current and passing after the shared source change. Eight path reports total 9,811 cases. The parent `func_80031FBC` still has other states and subpaths uncovered and remains assembly-backed. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Build and inventory

The source bundle builds successfully with 120 modules and 121 artifacts; `original_recovered_all.o` SHA-256 is `3335f3ed2886c9e503eef094cd83186f4a8367a6fffb28b219db47a20b98dce1`. It is relocatable and is not a matching DOL. Inventory marks all eight paths as path-only, with no function or byte credit. Coverage remains 1,365/2,381 functions and 270,452/771,668 game-specific bytes (32.4020%); 661 assembly fallbacks/489,668 bytes and 355 SDK/runtime functions/172,972 bytes. Inventory generation and 13-input reconciliation pass. No boot/play validation was performed.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/environment_process_paths.cpp` — SHA-256 `2af620844aed96dd86c557f182924754e21bc3e665ca19d641474a5e387bab9b`
- `research/environment_process_paths.ld` — SHA-256 `f0409223e37a3b1a5df0a7690ce86ff18dd57c6791d00cb94c6f440f3e9b697e`
- `tools/verify_environment_state3_subtype2_empty_list.py` — SHA-256 `6fd621af25ce161518da76e73aab5a7537dbb63076637dccb99b82e09ec90d6b`
- `tools/verify_environment_state2_threshold20_path.py`, `tools/verify_environment_state2_threshold70_all_arenas.py`, and five supporting environment path verifiers
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- Eight passing hash-bound reports in `build/research/`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next

1. Recover state-3 subtype 2's nonempty scan: entry filtering, distance/range comparisons, winner selection and its item/player callbacks. Use actual caller data where available.
2. Continue state 4 and other remaining states in `func_80031FBC`, then integrate more caller-derived environment behavior.
3. Continue the full-game backlog across collision/movement, player/combat, battle lifecycle, arenas, frontend, audio/runtime and executable layout/matching.

The whole-game decompilation remains active and incomplete.
