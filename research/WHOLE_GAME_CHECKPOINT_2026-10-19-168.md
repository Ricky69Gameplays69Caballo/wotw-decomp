# Whole-game decompilation checkpoint 168 — 2026-10-19

## Recovery increment

Added the state-9 path in `research/environment_state9_path.cpp`: increment the object byte counter modulo 256, call the verified `DeactivateObject__12CEnvironmentUc` helper when the result equals exactly `0x14`, and clear each loop entry's auxiliary word. The candidate is integrated into the original-source bundle. Its full original-DOL loop differential passes 1,794 cases: all 50 slots, threshold and wrap boundary values, randomized counters, and 8-object batches. It compares the complete 0x60000-byte environment fixture, r14-r31, f25-f31, stack, and isolated helper call arguments/order. The helper body is excluded from this path claim and remains separately verified.

The inventory now records 14 verified CEnvironment path segments. These are partial path results and do not add full routine or byte coverage. Original-source build and 13-input reconciliation pass. Inventory remains 1,396/2,381 routines verified; 275,080/771,668 game-specific bytes (33.0018%); 630 assembly fallbacks/485,040 B; 355 SDK/runtime routines/172,972 B.

The output is a relocatable source object, not a matching DOL. No boot/play validation was run. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state9_path.cpp` — `1c774641e649b74881856ac7eb974c9be5ca61545d240ec3e941ce40bd65732a`
- `research/environment_state9_path.ld` — `0451193edbb05186394de14405814da39869cafaf08f0f09f353a111850ff9c6`
- `tools/verify_environment_state9_deactivate_path.py` — `4197818ef4b021899ab5c6b466857f3c0bdefe4821eb55ca269304dd21d27d93`
- `tools/build_original.py` — `e674045b300dbebd8335cfe924c1592f99edc5516b537465e250b5525f6fafa8`
- `tools/build_full_game_inventory.py` — `f8fba5c2bc49037df4be9bf50ab1b8c3bc9bbc067973f21792797f120c31b234`
- `build/research/environment-state9-deactivate-path-verification.json` — `b982c7274c86760d2a2b7f86182695b528e108e0fed98679baecc6445dc2f58e`
- `build/original-build/original_recovered_all.o` — `686f3844874b0a5fc3a4a8de59b3a56046503e36a5e39817abb4ce98fdf03a39`
- `build/original-build/original_build_manifest.json` — `b0dd6c25537e00818851fc43191b15e05950fac33423a0f8ebae5ce07dda0eae`
- `research/FULL_GAME_PROGRESS.json` — `ef3d6dbf830d3784a6b09fca4b7f1313d67dabfd391da2dde74202973cb073e6`
- `research/MERGED_DECOMP_PROGRESS.md` — `1e715ce6a2b9a2859ab52921e4034815884a8bd075ab3c1a76187780328e51b6`

## Changed paths relative to preserved baseline

- `research/environment_state9_path.cpp`, `research/environment_state9_path.ld`
- `tools/verify_environment_state9_deactivate_path.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state9-deactivate-path-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue the unverified object states in the `func_80031FBC` parent path and build toward a full readable parent implementation; keep partial path verification separate from full routine credit. Continue other game systems and whole-binary matching in parallel as toolchain permits.

Whole-game decompilation remains active and incomplete.
