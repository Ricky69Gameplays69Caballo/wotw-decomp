# Whole-game decompilation checkpoint 176 - 2026-10-19

## Recovery increment

Started recovery of the state-6 branch in `func_80031FBC`. Added a readable C implementation of the transform segment from 0x80032768 through 0x80032890. It decodes the subobject byte at `+0x7A`, selects axis and signed magnitude (2, 15, 30, or 0), updates that vector component, and zeros the other two. The differential harness executes the pristine DOL at the original internal entry and compares the full object fixture, callee-saved GPR/FPR state, and CR7 EQ bit. It passes 1,024 cases: all 256 flag-byte values across three boundary vectors and one seeded random vector. This segment assumes the enclosing state comparison selected state 6 (CR7 EQ); subsequent classification, collision, physics, effects and loop tail are not covered.

The candidate is integrated into the original-source relocatable build and whole-game inventory. Original build, inventory generation and 13-input reconciliation pass. Since this is a partial path, coverage remains 1,396/2,381 complete verified routines and 275,080/771,668 game-specific code bytes (33.0018%); 630 assembly fallbacks/485,040 bytes and 355 SDK/runtime routines/172,972 bytes. No boot/play validation was run. The output is not a matching DOL; whole-game recovery remains incomplete.

Target DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state6_vector_offset.cpp` - `7709c37d0bcc1a09f09f93d1607ef281bf00b51faad34be172a1bf264e0ddd45`
- `research/environment_state6_vector_offset.ld` - `f6c62b2b789af7c5f11baf12da0effd3d85686f58155f4455e8c8a2275e49a6e`
- `tools/verify_environment_state6_vector_offset.py` - `00522095833ce24660c517b6d81995e1fa7fba91b0b35a4587ca1656ae3afa0e`
- `tools/build_original.py` - `de187eae735da134ce9c4fb4f1e0e3a511668a640382513dd1e58636bc183674`
- `tools/build_full_game_inventory.py` - `74796620974d3ac0964b75f884ee0f92699137f33f8904d78b98c207a79be684`
- `build/research/environment-state6-vector-offset-verification.json` - `60694788eb0a58bb712ba2d63fc11f6839d7bfb4430d7e527eac9f306e7c42cd`
- `build/original-build/original_recovered_all.o` - `06938356b7557f15243a63239511a973d257516368b04e4a86e4541c37de11f5`
- `build/original-build/original_build_manifest.json` - `c6bd2515e773b99a8e57d3fa956596ed63241ba48e8d2750f615c5db2c32556c`
- `research/FULL_GAME_PROGRESS.json` - `30ad44a6f1350a170ec495c9962becabf41818a268ee9946765a14823a44f9e0`
- `research/MERGED_DECOMP_PROGRESS.md` - `6284b7ec3b080cec87a6b0927e6680160ff1d8b9b028d74f26eb99ae14fa82ce`
- `baserom.dol` - `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json` - `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to preserved baseline

- `research/environment_state6_vector_offset.cpp`, `.ld`
- `tools/verify_environment_state6_vector_offset.py`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state6-vector-offset-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue state 6 after 0x80032890: follow branch selection, object state tags, collision-list inputs and physics helpers. Build a complete memory fixture for each branch and retain the original-object caller context before claiming larger coverage. Advance other game systems and original matching-build work across the whole executable as dependencies allow.

Whole-game decompilation remains active and incomplete.
