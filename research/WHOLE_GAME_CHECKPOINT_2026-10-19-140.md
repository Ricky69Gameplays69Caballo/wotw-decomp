# Whole-game decompilation checkpoint — subtype-2 no-selection timer path

## Recovery increment

Added `Func80031FBCState3Subtype2NoSelectionPath` to `research/environment_process_paths.cpp`. When the scan yields no player, owner kind 8 waits without advancing; other owner kinds increment the object's timer and float. The timer is compared against the wrapped 32-bit `10 * interval` threshold; reaching it sets state 9 and clears the subtype byte. The path also includes cleanup of shadow flags across all 50 object slots.

The verifier passes 1,060 full pristine-DOL comparisons using a nonempty scan with an incomplete player pointer pair. It covers all object slots, owner kinds including 8, timer and interval boundaries/wraparound, float edge values, full environment memory, preserved registers and stack. The previous kind-5/6/8 dispatch increment remains separately verified (478 cases).

All eleven environment-path verifiers were rerun against the changed shared source and pass 12,161 combined comparisons. `func_80031FBC` remains 5,548 bytes and assembly-backed; other branches and the whole-game backlog remain incomplete. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Build and inventory

The original-source relocatable bundle builds with 120 modules/121 artifacts. `original_recovered_all.o` SHA-256: `9d37f5dcfbd05c336c9b08759ca8bedb19858e1a12bba8cdfdb26144c9ecd6ea`; it is not a matching DOL. The inventory lists eleven current path-only entries, with zero routine/byte credit. Whole-function coverage remains 1,365/2,381 routines and 270,452/771,668 game-specific bytes (32.4020%), with 661 assembly fallbacks/489,668 bytes and 355 SDK/runtime routines/172,972 bytes. Inventory generation and 13-input reconciliation pass. No boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/environment_process_paths.cpp` — SHA-256 `093989f9cdbe3d27e4a64feb7e9c72e0acc719b23028ac1953ca0444ea7c9cf9`
- `tools/verify_environment_state3_subtype2_no_selection.py` — SHA-256 `a969ee82c3db47386bd2eb2c90b3f769bf4090e4558393c668700e5cb4b05271`
- `tools/build_full_game_inventory.py` — SHA-256 `e7c9f9f1dfdfbcaee6effd8ea7bbbd59263f4b72c475582bb47ad38863520ea4`
- `build/research/environment-state3-subtype2-no-selection-verification.json` — SHA-256 `bc1e0bdfbb095cb9c39fbf85c0d0b61e0c78771f274ef8626f2bc17dfad9603b`
- Ten sibling environment-path reports refreshed with current source/verifier/ELF hashes
- `research/FULL_GAME_PROGRESS.json`, `.md`, merged reconciliation output, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`

## Next

1. Recover the remaining subtype-2 owner branches after `0x8003256C`, then trace the subsequent state-3 handlers through the common loop tail.
2. Continue other `func_80031FBC` states with realistic object/player fixtures and preserve path-only evidence boundaries.
3. Continue whole-game recovery across collision/movement callers, player/combat, lifecycle, arenas, frontend, audio/runtime and executable layout/matching.

The whole-game decompilation remains active and incomplete.
