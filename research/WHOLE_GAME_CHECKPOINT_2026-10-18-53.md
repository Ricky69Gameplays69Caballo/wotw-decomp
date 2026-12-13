# Whole-game decompilation checkpoint — 2026-10-18 target dispatch and box scan

## Verified recovery this turn

Continued the original GTJE5L Rev 0 `func_8004AFAC` path work. Recovered three readable C++ slices and verified them against the pristine DOL:

- `0x8004B2A8-0x8004B2F8`: environment target-data virtual dispatch; 512 cases. The harness now models the live `r30` global base and `r0` selected index at this path boundary. The target-data virtual callback is controlled and recorded as an external dependency.
- `0x8004B2F8-0x8004B320`: conditional call to `func_8004A714` and low-byte store; 512 cases. The helper is controlled and recorded as an external dependency.
- `0x8004B320-0x8004B41C`: first containing environment-box selection, signed-byte index update and unchanged-selection owner-state latch; 512 cases. Includes counts through 255, boundary and unordered float inputs, and all owner states.

Together with the six prior paths, current path evidence totals 5,120 passing pristine-DOL comparisons. Normal-path coverage is contiguous from `0x8004B018` through `0x8004B41C`; the earlier no-target path remains separate. The parent function remains an assembly fallback. These candidates have zero full-function and byte-coverage credit and are research candidates compiled into the relocatable bundle, not replacements wired into the original call path.

## Build, metrics, and limits

`tools/build_original.py` succeeds with 112 source modules and produces a relocatable object, not a matching DOL. Inventory refreshed to 2,379 routines, 1,351 verified, 267,240 total verified bytes, 246,824 game-specific bytes (31.99% of 771,668), 671 assembly fallbacks (491,020 bytes), and 355 SDK/runtime routines (172,972 bytes). Reconciliation passes 13 inputs. No boot/play validation was run. DOL SHA-1 is still `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; `BASELINE_MANIFEST.json` and `baserom.dol` are unchanged. Full readable recovery and matching-DOL build remain incomplete.

## Incremental baseline diff

Added `tools/verify_player_combat_target_position_helper.py` and `tools/verify_player_combat_environment_boxes.py`; `tools/verify_player_combat_environment_dispatch.py` is now corrected for actual live register state at the path boundary. Modified `research/player_combat_paths.cpp` with the dispatch, helper connector, and environment-box candidates. Modified `tools/build_full_game_inventory.py` to list these path segments. Refreshed the nine `build/research/player-combat-*-path-verification.json` reports, `research/FULL_GAME_PROGRESS.json/.md`, `research/MERGED_DECOMP_PROGRESS.json/.md`, and the original-source build outputs. `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt` now point to this checkpoint.

## Next work

Continue from `0x8004B41C` through the following collision/target and output-position logic, inspecting all live register and dependency state at each bounded slice. Then resume across other combat and battle systems and continue the broader whole-executable backlog. Keep path evidence separate from whole-function and byte metrics.

## SHA-256 evidence

- `research/player_combat_paths.cpp`: `fcd2d44b08d121a02bbbeecd40482ebda24fa507e6a455c3ac4a780e6086bcfa`
- `research/player_combat_paths.ld`: `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`
- `tools/verify_player_combat_environment_dispatch.py`: `cf28aad27666dba5547c246abcbfc05785892cee8baed6ac6cac008b8065163f`
- `tools/verify_player_combat_target_position_helper.py`: `b5ac14de37292c4d917603a726ede1ae0f5ed667e86288e82d0f9e6af9c2ed53`
- `tools/verify_player_combat_environment_boxes.py`: `68d8702286df481beb3d556de5d3020f7d6c7df915d4fb1d8a70632f9db9e1ee`
- `tools/build_full_game_inventory.py`: `e29b187125058477a2cef74cef2c1a228b3b923d3963d43d7aa9d67d8ab36400`
- `research/FULL_GAME_PROGRESS.json`: `8b63d295eb825a50d90793dee23624bf260c74367a336ff2df7be99ad1a5eaf7`
- `research/MERGED_DECOMP_PROGRESS.json`: `90266188279e6e6121faaf3d8b3541f8e1d4e9a4048778feb0eb9902c854d92e`
- `build/research/player-combat-environment-dispatch-path-verification.json`: `17f84d6975403e93a0dab7f70e77a0f942952e8428c19624316a4c556775a410`
- `build/research/player-combat-target-position-helper-path-verification.json`: `f67c8d01c1caef2a828d6c720263af47d6d25d31370d9871c2e21df709b6de66`
- `build/research/player-combat-environment-boxes-path-verification.json`: `950141199e2cafdf2e6123b0ca126f38e34604a9fb3fffe79d00cd6687dac26d`
- `build/original-build/original_build_manifest.json`: `6311ebb669b6e8011efd3e9af7ae3005cfb2970f3d59cdc0fe47309b320d73e4`
