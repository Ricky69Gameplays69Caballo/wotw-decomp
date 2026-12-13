# Whole-Game Decompilation Checkpoint 215 — 2026-10-19

## Completed

Recovered and integrated complete 556-byte `func_800BCB68` in `research/renderer_transform_candidates.cpp`. It initializes the corner scratch and homogeneous vector, applies the 4×4 transform to the input corner and the subsequent corner sequence, and accumulates the transformed min/max bounds. The exact PPC switch sequence and fixed homogeneous component were retained.

Differential verification passed 521 pristine-DOL cases. Fixtures covered directed translations, reflection, shear and axis permutations plus randomized corners and matrices. Compared both four-float outputs, all 0x24 bytes of corner/matrix scratch, callee-saved GPRs and stack. Its existing 208-byte `func_800B6E14` matrix-vector helper executed from the pristine DOL in both original and candidate runs.

The original-source build succeeded; inventory refresh and 13-input reconciliation passed. The new routine adds one verified function and 556 bytes over checkpoint 214.

## Whole-game inventory

- Catalogued routines: 2,384
- Complete verified routines: 1430 (279692 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 259276 / 771,668 bytes (33.5994%)
- Assembly fallback: 599 routines / 480428 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/renderer_transform_candidates.cpp`: `fd7b8cafdecca889c53943b0704818adc501d0aee5629513b018f206c6fd17fe`
- `research/renderer_transform_candidates.ld`: `00eb5ba48b73a76ab0db819778fa091bfb694c93444eef9c944c35ed2e6712d5`
- `tools/verify_renderer_transform.py`: `679c019c44b9ffe4a03790f68aea0b4bad25b24f406fee8067179ac5ab24d79e`
- `tools/build_original.py`: `f236c07471804ac8bae1fee3ae04f93f45b9377abcdde35bbbbb454767a89876`
- `tools/build_full_game_inventory.py`: `130b47777b78c4d3e4cdb9340a8dd43fff8e754831fea43eb3e351a7771af034`
- `build/research/renderer-transform-verification.json`: `2a1e291963c51bbf3feeb6efeaa71ea3e41b36033ff235bf7701df27c12e0b71`
- `build/original-build/original_build_manifest.json`: `3e53c78ed20a61a67942b61cf35fe4afc2b6e1e5ee282b84f6a4661d2b471c8d`
- `research/FULL_GAME_PROGRESS.json`: `344a7621050774d09d31164ede2bfd05bc50a06f7fd4f2d710954a375309a994`
- `research/FULL_GAME_PROGRESS.md`: `fc25d701d5ff66f3c3dffd2444a7f316c543ba725737791bfe7d1ff726f9f8dc`
- `research/MERGED_DECOMP_PROGRESS.json`: `f68149cf4e19c0b92e9ba0d0f1b0529ff586841df4c14ca056d9acd7e8f983cd`
- `research/MERGED_DECOMP_PROGRESS.md`: `2f2253134dc9bbf0cbd7218a2f31648027a4b09cd82e24779069de8cf666591a`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Recover adjacent `func_800BCD94`, then compose the transform helper with its clipping and render-list callers. Continue the complete game objective across all remaining subsystems and matching/layout work.
