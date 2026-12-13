# Whole-Game Decompilation Checkpoint 196 — 2026-10-19

## Completed

Recovered `func_800C9574` (88 bytes), a three-argument file-open wrapper. The wrapper clears the SDA error word at `0x80259F48`, forwards all three arguments to `func_800C78B8`, and writes the error output only when the result is `-1` and the helper sets a nonzero error. Its helper is intercepted identically in both runs. 256 pristine-DOL differential cases cover forwarding, reset, `-1`/non-`-1` results, zero/nonzero helper errors, output preservation/update, stack/SDA and callee-saved registers. Report status is `passed` and hashes bind the DOL, candidate, linker script, verifier and compiled ELF.

The candidate is integrated in the original-source relocatable bundle and counted in the full-game inventory. `tools/build_original.py`, `tools/build_full_game_inventory.py`, and `tools/reconcile_decomp_progress.py` succeeded; reconciliation checked 13 inputs. No full-DOL rebuild or boot/play validation was performed. The original-source bundle remains nonmatching.

## Whole-game inventory

- Catalogued routines: 2,381
- Complete verified routines: 1,412 (276,172 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 255,756 / 771,668 bytes (33.1433%)
- Assembly fallback: 614 routines / 483,948 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest unchanged: SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to `BASELINE_MANIFEST.json`

- `research/func_800C9574_candidates.cpp`
- `research/func_800C9574_candidate.ld`
- `tools/verify_func_800C9574.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/func-800c9574-verification.json` and its compiled candidate object/ELF
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Evidence hashes

- `research/func_800C9574_candidates.cpp`: `9a0a4b94965b02eb5d4f69928545c256757a332e672c3c2b69749b4643e794e5`
- `research/func_800C9574_candidate.ld`: `e3e4d26f439b55af9bdfc96e18fe0afd793d1b861b4b14ed09b30e6ef2fdbcb4`
- `tools/verify_func_800C9574.py`: `be924b8134afa6fcaef5c8933f0b6a0c3a4ad2bc773b7d1e5adc9d3d1cfbc2bc`
- `tools/build_original.py`: `fe9bf0acf0870ea9b7140bcc5b82c202e01270c219831a3f14808568c6c6451c`
- `tools/build_full_game_inventory.py`: `1648471d94e8c731b2bec1cfeced02416e2f48b84c2f63a9a27bfa065a0389fc`
- `build/research/func-800c9574-verification.json`: `84afb5abd4b71a152d43af5209d45b533d4a2d3da77b9ce3e8b724b1acd20a74`
- Candidate ELF: `5a0c79f0a6126eb1a8eb58b0b1f5c452e69a3d5ed139eb0aa8c4b1190c6ef011`
- `build/original-build/original_recovered_all.o`: `8c79018c5d95de1ab8e40723f778b22a1ae88d023afbc4fcfe4b8314b15c1ee0`
- `build/original-build/original_build_manifest.json`: `364da34b263da37b55c232ea68ba218adb51cdc5d8e2198bbe8916f1988be202`
- `research/FULL_GAME_PROGRESS.json`: `23ee80690497b62992558c3e8d5d64d8a94f261ff8930121f24d847f29a7bccf`
- `research/FULL_GAME_PROGRESS.md`: `85398690e2883926139eef0e6b774775d9342e832139d1fee9fc887b07bf1a2e`
- `research/MERGED_DECOMP_PROGRESS.md`: `5650c56bd90ee43ac0b362dd7366116ab863aae833d4ec0d13fe84952a51c775`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Continue whole-game work across gameplay and engine systems using the global inventory and caller/dependency evidence. Candidate targets include the adjacent file-server wrappers and unresolved engine, player, arena, and frontend paths; do not spend the assignment only on leaf wrappers. Expand verification to real callers/assets where available. Keep matching-DOL work separate from readable-source recovery and record the exact remaining toolchain gap. The whole-game assignment remains in progress.

