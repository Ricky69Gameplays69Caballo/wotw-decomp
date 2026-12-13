# Whole-game decompilation checkpoint 177 - 2026-10-19

## Recovery increment

Extended state-6 subtype-2 recovery through the collision helper boundary at 0x8002C414. The readable candidate prepares the stack descriptor and applies the pre-collision updates: add frame delta to the timer with a -5 clamp, increment/reset the byte counter, advance vertical position unless the subobject is in state 8, and damp x/z velocity by 0.9. The verifier compares the complete 0x1C00-byte object, descriptor fields, conversion scratch, and integer call arguments at the original helper boundary. It passes 324 cases covering counter thresholds/wrap, subobject states 0-255, byte conversion values, force flags, timer and delta boundaries, and randomized object values. The collision helper is intercepted; collision response and the post-call state machine remain outside the claim.

Candidate is integrated in the original-source relocatable build and inventory. Build, inventory generation and 13-input reconciliation pass. This is partial path coverage: full verified routines remain 1,396/2,381; game-specific bytes remain 275,080/771,668 (33.0018%). Assembly fallback is 630 functions/485,040 bytes; SDK/runtime is 355 routines/172,972 bytes. No boot/play validation was performed, and the output is not a matching DOL. Whole-game task remains active and incomplete.

DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state6_subtype2_collision_setup.cpp` - `6710e412b9b1b59284483f3d3af1f9953e7b6ad3364f2c8aa825b75d2f246aee`
- `research/environment_state6_subtype2_collision_setup.ld` - `f6c62b2b789af7c5f11baf12da0effd3d85686f58155f4455e8c8a2275e49a6e`
- `tools/verify_environment_state6_subtype2_collision_setup.py` - `9fe2c02e420a1ae4827be7bcb417f361c09962e56d300f72cb85551adf8b7024`
- `tools/build_original.py` - `27981bd4731848263ba3dfe3f618e305aca642f33e5d3d3d858a39cd9bc87aed`
- `tools/build_full_game_inventory.py` - `db500ea954b7d09366fa32f9199f99b2668fc11ddffcf7707771a0cb0dc53921`
- `build/research/environment-state6-subtype2-collision-setup-verification.json` - `375fb5358ad5eb1aff6928786128ffa9713d4b5788da93e9f481af1cdadea735`
- `build/original-build/original_recovered_all.o` - `58b7125f27590e8e8134357d756e9e21a371169c2296b4d0638483703958ad0f`
- `build/original-build/original_build_manifest.json` - `55791f6dfa75864f6c35045e8f5b146c5a79f6d92d53acaa25d8da6375cbd7ee`
- `research/FULL_GAME_PROGRESS.json` - `d785e20faa77707bccbc986510bfad0787326069f3d7887eff53c189ed52c830`
- `research/MERGED_DECOMP_PROGRESS.md` - `c28d5bed107c819030993bb4eddb193b7bff817f0668e7a929a2c651950f0fba`
- `baserom.dol` - `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json` - `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to preserved baseline

- `research/environment_state6_subtype2_collision_setup.cpp`, `.ld`
- `tools/verify_environment_state6_subtype2_collision_setup.py`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state6-subtype2-collision-setup-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue the subtype-2 state-6 path after the collision call, checking the returned collision state, threshold tests and later collision-triggered effects with full collision/environment fixtures. Then investigate state-6 subtype 3 and the main fallback branch, keeping dependent collision behavior isolated only when the verified semantics are independently known. Continue across the whole-game subsystem backlog and matching build axis.

Whole-game decompilation remains active and incomplete.
