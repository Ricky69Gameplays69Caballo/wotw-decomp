# Whole-game decompilation checkpoint — 2026-10-18 flag gate and distance

## Verified recovery

Closed the `0x8004B41C-0x8004B448` gap with candidate `Func8004AFACTargetFlagGatePath`. It reads the selected-record halfword flag at the computed record offset and the owner's secondary flag; either specified bit clears the stack-local target value, otherwise it preserves the incoming value. The pristine-DOL verifier passes 512 cases covering all four gate combinations, randomized halfwords, offsets, and prior values.

The target-distance slice `0x8004B448-0x8004B488` also passes 512 cases. It computes target-minus-owner into the original stack scratch vector, calls the original `MATHS_VectorMagnitude` at `0x800037C0` unchanged, and stores the distance to instance+`0x8C`, including randomized IEEE-754 patterns and signed-zero, subnormal, infinity, and quiet-NaN edges.

All eleven current `func_8004AFAC` path reports pass 6,144 combined DOL comparisons. Normal-path evidence is now contiguous from `0x8004B018` through `0x8004B488`; the no-target early-return path is also verified separately. These are partial path claims only: the parent remains assembly-backed and receives no full-function or byte credit. Candidate routines compile into the relocatable research bundle but are not yet connected to replace the original function's assembly call path.

## Build and inventory

The original-source relocatable build succeeds with 112 modules; it is not a matching DOL. Inventory: 2,379 routines, 1,351 verified; 267,240 total verified code bytes, 246,824 game-specific bytes (31.99% of the 771,668-byte game-specific denominator); 671 assembly fallbacks (491,020 bytes); and 355 SDK/runtime routines (172,972 bytes). Reconciliation passes 13 inputs. No boot/play validation was performed. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; `BASELINE_MANIFEST.json` and `baserom.dol` remain unchanged. Full readable recovery and matching-DOL work are incomplete.

## Incremental baseline diff

Modified `research/player_combat_paths.cpp` and `tools/build_full_game_inventory.py`; added `tools/verify_player_combat_target_flag_gate.py`. Reran all eleven path verifiers after the final shared-source update. Refreshed path reports under `build/research/`, `research/FULL_GAME_PROGRESS.json/.md`, `research/MERGED_DECOMP_PROGRESS.json/.md`, and `build/original-build/` outputs. Updated `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt`.

## Next work

Continue at `0x8004B488` through distance comparison, target selection, and output-position behavior. Ground each slice's incoming state in preceding instructions, then move across the broader combat/battle and other executable subsystems. Keep whole-function and binary matching work on the backlog.

## SHA-256 evidence

- `research/player_combat_paths.cpp`: `73881905f8a2a57d72c01571c8268b594eeceaa1e53c7cceb33c20360e61d3f3`
- `research/player_combat_paths.ld`: `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`
- `tools/verify_player_combat_target_flag_gate.py`: `f488d6377da85990e71ba6e18f9ec0007e91a12a53e67a543eeac3c55a9aeda6`
- `tools/verify_player_combat_target_distance.py`: `b74a7f6ba5886f5e2b6c692b1e297e360290f4194532927ff7707ec01d9ba366`
- `tools/build_full_game_inventory.py`: `08874328c4768d8455052406432e716d6521193e71f11db0e3297348f016e44d`
- `research/FULL_GAME_PROGRESS.json`: `bc805042cb262b9c3fd02e23dd0bdb1781f69e7b058b54623d26152d88de735b`
- `research/MERGED_DECOMP_PROGRESS.json`: `90266188279e6e6121faaf3d8b3541f8e1d4e9a4048778feb0eb9902c854d92e`
- `build/research/player-combat-target-flag-gate-path-verification.json`: `75b943e0591d39404818e68d775f3b25a3d4d6d4edf191d5b31002da4789e0dc`
- `build/research/player-combat-target-distance-path-verification.json`: `78e8894995333acacca65a1a77bc255820d2382268821d5b6a3c94b4013f9803`
- `build/original-build/original_build_manifest.json`: `62d35aec73c806979868269bcfb7faa23f45df5e1c1a6631855864dd53e2c07a`
