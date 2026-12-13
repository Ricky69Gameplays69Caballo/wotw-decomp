# Whole-game decompilation checkpoint 171 — 2026-10-19

## Recovery increment

Added `research/environment_state5_nonbomb_path.cpp`, covering the false-result branch of the state-5 bomb classifier in the full 50-entry `func_80031FBC` loop. State-5 entries call the independently verified `IsObjectABomb` dependency; the verifier forces its result false and checks that execution reaches the common auxiliary-word clear. The full original-DOL differential passes 614 cases across every table slot, empty/all-active and randomized multi-object fixtures, classifier arguments/order, complete environment memory, preserved GPR/FPR state, and stack. Only the classifier-false result path is claimed; bomb-true behavior remains unimplemented in this segment.

The source is integrated into the original-source bundle. All 17 tracked CEnvironment path segments are current and verified, but they are partial paths and add no full-function or byte coverage. Original-source build succeeds; inventory/reconciliation pass across 13 inputs. Whole-game inventory remains 1,396/2,381 verified routines, 275,080/771,668 game-specific bytes (33.0018%), 630 assembly fallbacks/485,040 B, and 355 SDK/runtime routines/172,972 B.

Build output is relocatable, not a matching DOL; no boot/play validation was run. Target DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state5_nonbomb_path.cpp` — `d28b4dfa216577c5db734b014e185ce0fd651506cca0f398a8907a637b6d2e5b`
- `research/environment_state5_nonbomb_path.ld` — `bfa4eeec1f36d33e2db95cead4043c4b50b9e4643fe46086acc2a629931c9085`
- `tools/verify_environment_state5_nonbomb_path.py` — `f55d4a894abe4477ba5575a10ff5b98c915da327d6806bc73d9233762a59564a`
- `tools/build_original.py` — `9580024b75bfa3351e5bc4de5ae868b8c797bd56792d97a1fd535a6c534d5126`
- `tools/build_full_game_inventory.py` — `aacd79bd6883089626f70ac7863739aaab4d14e72a06109d170cdb0dc2a73120`
- `build/research/environment-state5-nonbomb-path-verification.json` — `60aabf692d50d18667ede511ae2d52b40937300e02900368930816047604e7b4`
- `build/original-build/original_recovered_all.o` — `adc24d5f953a3d13c6807271c060312597628a231b03b711c6456c33fd70c15e`
- `build/original-build/original_build_manifest.json` — `799ae17ef8ac89ad2fe66d991831a46f90ee880daff9d86bb43c91fa0e8c4d38`
- `research/FULL_GAME_PROGRESS.json` — `6e4311cfe6c419055912cb57ab86bcb1b7179d1141c8212aff7b00e049a7e1ec`
- `research/MERGED_DECOMP_PROGRESS.md` — `953ce3960eece2b44d823a589c87eff9e0ea6eab62a8d43e0240bef0c9923b18`

## Changed paths relative to preserved baseline

- `research/environment_state5_nonbomb_path.cpp`, `research/environment_state5_nonbomb_path.ld`
- `tools/verify_environment_state5_nonbomb_path.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state5-nonbomb-path-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue the state-5 bomb-true explosion/deactivation sequence with its timer, effect, audio, and player interactions; investigate state-6 collision/physics with full fixture dependencies. Keep these partial path claims separate from full parent reconstruction and continue the remaining game-wide subsystems and matching-build work.

Whole-game decompilation remains active and incomplete.
