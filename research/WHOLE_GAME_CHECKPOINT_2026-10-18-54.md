# Whole-game decompilation checkpoint — 2026-10-18 target distance path

## Verified recovery

Continued `func_8004AFAC` from the verified environment-box scan. Added readable candidate `Func8004AFACTargetDistancePath` for DOL `0x8004B448-0x8004B488`. It subtracts the owner position from the target position into the original stack scratch vector, calls the original `MATHS_VectorMagnitude` at `0x800037C0` unchanged, and stores the returned distance at instance+`0x8C`. The path passes 512 pristine-DOL comparisons over randomized and edge IEEE-754 bit patterns, including signed zero, subnormals, infinities, and quiet NaNs, comparing the entire instance and the vector/input state.

The ten current `func_8004AFAC` path reports total 5,632 passing cases. The normal branch has contiguous evidence from `0x8004B018-0x8004B488` except `0x8004B41C-0x8004B448`, a flag-gate slice still to recover. The separate no-target early-return path is also verified. No path grants full-function or byte coverage credit; the parent function remains assembly-backed. These are research-only candidates included in the relocatable object bundle, not yet wired into the original call path.

## Build and inventory

The original-source relocatable build succeeds with 112 modules. It is not a matching DOL. Inventory: 2,379 routines, 1,351 verified, 267,240 total verified code bytes; 246,824 game-specific bytes (31.99% of 771,668); 671 assembly fallbacks (491,020 bytes); and 355 SDK/runtime routines (172,972 bytes). Reconciliation passes 13 inputs. No boot/play validation was run. The original DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; `BASELINE_MANIFEST.json` and `baserom.dol` remain unchanged. Whole-game readable recovery and matching-DOL work are incomplete.

## Incremental baseline diff

Modified `research/player_combat_paths.cpp` to add the target-distance path; added `tools/verify_player_combat_target_distance.py`; modified `tools/build_full_game_inventory.py` to inventory the path. Reran all ten `func_8004AFAC` path verifiers against the final candidate source. Refreshed `build/research/player-combat-*-path-verification.json`, `research/FULL_GAME_PROGRESS.json/.md`, `research/MERGED_DECOMP_PROGRESS.json/.md`, and `build/original-build/` outputs. `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt` point to this checkpoint.

## Next work

Recover the flag gate at `0x8004B41C-0x8004B448`, then continue distance-selection and target-output logic from `0x8004B488`. Keep live GPR/FPR and stack inputs grounded in the preceding DOL instructions. Continue across the full executable beyond this combat path; the whole-game objective is not complete.

## SHA-256 evidence

- `research/player_combat_paths.cpp`: `0ec8909ade296f23562104504654c22127c65dcb6ba27e5b4b6fe7c384413666`
- `research/player_combat_paths.ld`: `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`
- `tools/verify_player_combat_target_distance.py`: `b74a7f6ba5886f5e2b6c692b1e297e360290f4194532927ff7707ec01d9ba366`
- `tools/build_full_game_inventory.py`: `9be4c5b26b21c3348fa004f39bfafc8466f6a7cd0a891bd621603e09394bfeb4`
- `research/FULL_GAME_PROGRESS.json`: `c5f46018c1608266b81fc433bd054819d30e6c64bbb80c14be3214cb2485559b`
- `research/MERGED_DECOMP_PROGRESS.json`: `90266188279e6e6121faaf3d8b3541f8e1d4e9a4048778feb0eb9902c854d92e`
- `build/research/player-combat-target-distance-path-verification.json`: `94e166fb0a72904ae976dcb0fe50bff6e95caeaa4a5834742432f923a252752e`
- `build/original-build/original_build_manifest.json`: `8b7252ce5998a734ff3cadae8dc5cd33873d1f5a249b61666c7373c9f86eee37`
