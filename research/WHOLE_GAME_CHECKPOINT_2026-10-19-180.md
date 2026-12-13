# Whole-game decompilation checkpoint 180 - 2026-10-19

## Recovery increment

Expanded the state-6 collision-return-zero settle path to include subobject state 8 when the secondary timer flag is clear. This case integrates position and performs the floor/state-12 test, then follows the state-8 join that skips the +6 internal component advance. The prior state-not-8 clear/raised threshold branches remain covered. Pristine-DOL differential testing passes 1,454 cases with full object memory and state-change call comparisons. The threshold-raised state-8 subpath and nonzero collision return remain excluded.

Original-source build, inventory and 13-input progress reconciliation pass. Partial paths do not increase complete-function totals: 1,396/2,381 functions, 275,080/771,668 game-specific bytes (33.0018%); 630 assembly fallbacks/485,040 bytes; 355 SDK/runtime routines/172,972 bytes. The relocatable output is not a matching DOL; no boot/play validation was run. Whole-game recovery remains active and incomplete.

DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state6_no_collision_settle.cpp` - `dd76e19b2ffedfb6c93b09271553ae0df01d463cdfe0e2b1dbab0823a4537a2e`
- `research/environment_state6_no_collision_settle.ld` - `f6c62b2b789af7c5f11baf12da0effd3d85686f58155f4455e8c8a2275e49a6e`
- `tools/verify_environment_state6_no_collision_settle.py` - `944b96ed51f813189c3605c7d404bc260cd2ee288d76390e27e5e93bfb10ff6b`
- `tools/build_original.py` - `8c3f7c03f924cfedd3b7f2179c020b95b8a4e329883deda188be83c4482e29e6`
- `tools/build_full_game_inventory.py` - `31ebc98498dd89e94ce6142a702b36037c32b3aecb45ae5846690e0a84742c40`
- `build/research/environment-state6-no-collision-settle-verification.json` - `59bae808a224504734ec420712ea56ece82c9764b35191e29e18e8caf0278153`
- `build/original-build/original_recovered_all.o` - `3513bbdb0d79041758ca1b85d406f5accd20be72e19ce0aa4c2163b6cfa28e02`
- `build/original-build/original_build_manifest.json` - `1eebb68c16cc3487ba5d09106e389e3c56e52c97323eadb3b13438ecdf6309dc`
- `research/FULL_GAME_PROGRESS.json` - `e3adbc3eae65719b4d114ef7813d98d21406a10e4a9e02a7115c957a06da962e`
- `research/MERGED_DECOMP_PROGRESS.md` - `b0379d0a172f88f49cd5c4314275b822086d29dce46b7c69296cc1915322cb5a`
- `baserom.dol` - `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json` - `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to preserved baseline

- `research/environment_state6_no_collision_settle.cpp`
- `tools/verify_environment_state6_no_collision_settle.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state6-no-collision-settle-verification.json`
- `research/MERGED_DECOMP_PROGRESS.md` - `b0379d0a172f88f49cd5c4314275b822086d29dce46b7c69296cc1915322cb5a`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Recover threshold-raised state-8 handling with the frame descriptor and helper dependencies populated, then nonzero collision-return paths. Continue subtype-3/state-6 and the broader unverified combat, animation, renderer, frontend, audio, runtime and linker-layout work. Whole-game progress and matching DOL remain unfinished.

Whole-game decompilation remains active and incomplete.
