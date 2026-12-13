# Whole-Game Decompilation Checkpoint 218 — 2026-10-19

## Completed

Composed complete `PSR_ClipAndAddObjectToRenderList` (460 bytes), `func_800BC4E4` (424 bytes), and `func_800BCB68` (556 bytes) into one readable candidate. Whole-parent differential verification passed 1,440 pristine-DOL scenarios. All 4,320 calls to the existing DOL `func_800B6E14` matrix-vector routine executed normally; their matrices and vectors matched. Comparisons covered return, queue counters and arrays, parent field, clip counters/corner, bounds outputs, transformed vectors, callee-saved GPRs and stack.

The DOL caller leaves the fourth word of its local input corner uninitialized. Since the candidate uses a different stack frame, that scratch word is explicitly excluded from the comparison. The homogeneous W used in every transform is set to 1 in both runs, and the transformed XYZ outputs and clipping decisions match.

Standalone checks: 576 cases for the clip predicate with transform composed, 521 cases for the transform helper, 1,072 cases for render-record partitioning, and 128 cases for the renderer magic guard. The partition suite excludes NaN data after a NaN-containing DOL fixture did not terminate within the instruction budget.

Inventory remains 1,432 verified routines; this composition strengthens the dependency-chain evidence without additional function or byte credit. Original-source build is successful; full inventory refresh and 13-input reconciliation passed. The build remains relocatable/nonmatching, with no boot/play validation.

## Whole-game inventory

- Catalogued routines: 2,384
- Complete verified routines: 1432 (280152 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 259736 / 771,668 bytes (33.6590%)
- Assembly fallback: 597 routines / 479968 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Evidence hashes

- `research/renderer_clip_add_candidates.cpp`: `51bd4d0d38f41fd2b874a2051f1126c755c2ebc9270191a766006f85d90169d9`
- `research/renderer_clip_add_candidates.ld`: `6792ce5012c866a45f01c558c72b46a7cfd6f1209bc2b3591319337b6b8a54a1`
- `research/renderer_clip_test_candidates.cpp`: `05863152d66082bb30add9047002ed5233e58b9cc1886101ceef30cfcb6001e5`
- `research/renderer_clip_test_candidates.ld`: `daa85372e0cfc53d301989341e20d5b0e31b93fc7dbb927a66887589a516969f`
- `research/renderer_transform_candidates.cpp`: `fd7b8cafdecca889c53943b0704818adc501d0aee5629513b018f206c6fd17fe`
- `tools/verify_renderer_clip_add.py`: `e37881138a3d13d0d72391f870c7687aa2d1f0b83e112cde2f750a92aac9f5af`
- `tools/verify_renderer_clip_test.py`: `3bc4d348877b41b4118717ed8d61c02a95a4b5af9cd4627701e20dc70420dbf8`
- `build/research/renderer-clip-add-verification.json`: `dd726ea30c9e90bef4515ea76eb8b64d6ceff1e619baa2363bd6b6bea816d96d`
- `build/research/renderer-clip-test-verification.json`: `5597291fc14b2bc4bf9e28ee10b4f0611c325a1ae394a8225be3bacbcf5c5b7c`
- `build/research/renderer-transform-verification.json`: `2a1e291963c51bbf3feeb6efeaa71ea3e41b36033ff235bf7701df27c12e0b71`
- `build/original-build/original_build_manifest.json`: `73149482145b7e5c0e3d496840446e54999e62903f9a9087d2ce946f119d0c36`
- `research/FULL_GAME_PROGRESS.json`: `da2c580175efe2401318ffc44a0a6275c9b783002ea0e65500563e5dde775dbd`
- `research/FULL_GAME_PROGRESS.md`: `7ea65a2842da8c7c2de761e0cef83db99f2a1d41edd32152861b78005603599b`
- `research/MERGED_DECOMP_PROGRESS.json`: `031f756428e0407db9cd769cf6f2913b0c821e6ed797dde004ac2b141ff94382`
- `research/MERGED_DECOMP_PROGRESS.md`: `5675b1f200cbb326b05a0c9962c0bcb3030096670f9dc9858f9a9db43914be48`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue adjacent renderer recovery at `func_800BCFBC` while resuming broad whole-game recovery and original DOL matching/layout.
