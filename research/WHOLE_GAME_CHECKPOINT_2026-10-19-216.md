# Whole-Game Decompilation Checkpoint 216 — 2026-10-19

## Completed

Recovered and integrated `func_800BCD94` (388 bytes), a render-record partition routine over 8-byte records and their depth values. It maintains the original cursor/pivot/swap scratch globals, scans inward with the original unsigned/ordered floating comparisons, swaps records byte-for-byte, and returns the partition index in `r3`. Differential verification passed 1,072 pristine-DOL cases covering singleton, ordered/reversed ranges, duplicate values, finite values, infinities and signed zero. Comparisons included the returned partition index, complete raw array bytes, cursor and swap-temp globals, callee-saved GPRs and stack. One NaN-containing DOL fixture failed to terminate within the instruction budget; NaNs are therefore outside the passing suite and need separate bounded-loop analysis.

Checkpoint 215's `func_800BCB68` (556 bytes) remains integrated. It transforms the corner sequence through the matrix and folds results into output bounds; 521 pristine-DOL comparisons passed, including translations, reflections, shears, axis permutations and randomized inputs. The 208-byte `func_800B6E14` dependency executed from the pristine DOL in both runs. Its report compares both four-float outputs, scratch, preserved GPRs and stack.

The original-source build succeeded after integrating both functions; inventory refresh and 13-input reconciliation passed. Checkpoint 216 adds the 388-byte partition routine over checkpoint 215.

## Whole-game inventory

- Catalogued routines: 2,384
- Complete verified routines: 1431 (280080 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 259664 / 771,668 bytes (33.6497%)
- Assembly fallback: 598 routines / 480040 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/renderer_transform_candidates.cpp`: `fd7b8cafdecca889c53943b0704818adc501d0aee5629513b018f206c6fd17fe`
- `research/renderer_transform_candidates.ld`: `00eb5ba48b73a76ab0db819778fa091bfb694c93444eef9c944c35ed2e6712d5`
- `tools/verify_renderer_transform.py`: `679c019c44b9ffe4a03790f68aea0b4bad25b24f406fee8067179ac5ab24d79e`
- `research/renderer_partition_candidates.cpp`: `64c26f355e475b25756d3706234a4373c9641eb2ac90e3675caf88c128def1af`
- `research/renderer_partition_candidates.ld`: `acb58a8d85999dd6e330ddc5bf1c442ba90cfc1b1c84899b19cc512237629eeb`
- `tools/verify_renderer_partition.py`: `c12683807884dabf0cd74a5ca47e4b3183effe45afe9522a5c3b0f569549251c`
- `tools/build_original.py`: `e7a422a9359af4e9ea0bd09b7d80d9423eadbc3817e2e284e83e84b9f7e07056`
- `tools/build_full_game_inventory.py`: `6b99f9e0d8d442352d21cd2ab7b5438aa96935c8789c85d330f1b8ddd8277456`
- `build/research/renderer-transform-verification.json`: `2a1e291963c51bbf3feeb6efeaa71ea3e41b36033ff235bf7701df27c12e0b71`
- `build/research/renderer-partition-verification.json`: `5cf744f8b2acdc34c06a4cb6adb7b574cee3d4faccabf9b28d5f6bffb3270e84`
- `build/original-build/original_build_manifest.json`: `72240194b11b4de23451b278c869de6510350cc0854fd5d2ad2f938a62a602fd`
- `research/FULL_GAME_PROGRESS.json`: `8893c296aecb3ddd95dba5a35d5bd163bd0988e32e744df8b719195992b4c2fe`
- `research/FULL_GAME_PROGRESS.md`: `2e30a3152242e247d59da2ca51a3854ac83523b39a47c1861d893eb32fc14fe6`
- `research/MERGED_DECOMP_PROGRESS.json`: `4cab6e9a20daa786da8ebcb92a83002902660de9ab11d764733acba56658c761`
- `research/MERGED_DECOMP_PROGRESS.md`: `7f5cdf0e8ae76da2c35b26be21c84af6efe36ec3bbdff9a4dadadd4970e10598`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Analyze the NaN nontermination boundary, inspect the adjacent guard routine `func_800BCF18`, and compose the transformed-bounds helper with the clip predicate and render-list path. Continue the full game objective across the remaining subsystems and original linking/layout.
