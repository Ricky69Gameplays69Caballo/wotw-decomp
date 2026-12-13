# Whole-game checkpoint 237 — renderer cleanup and curve evaluator

Recovered and integrated `func_800C5BB0` (752 bytes), the per-resource renderer update routine, and `func_800C5EA0` (412 bytes), its interpolation-curve evaluator. The sweep helper `func_800C5504` now has its second cleanup dependency recovered.

`func_800C5BB0` passed 256 pristine-DOL comparisons with the recovered `func_800C5EA0` candidate linked into its verifier. The cases cover inactive and active slots, both coordinate modes, below-minimum and outside-range positions, early cleanup, optional second renderers, fades, and global curve control. Its other math, setter, logger, and resource-time helpers executed directly from the DOL. `func_800C5EA0` passed 768 comparisons across selector combinations, zero-denominator repair, varied values, NaN, and infinities, using the original `func_800C603C` and `func_800811DC` dependencies. Its invalid-selector logger fallback was not exercised; `func_800C603C` returns selector values 1–4 on the tested input domain.

The original-source relocatable build passed with both candidates integrated. Inventory refresh and 13-input reconciliation passed. Inventory: 1,455/2,385 catalogued functions; 286,116 verified bytes including 20,416 SDK/runtime bytes; 265,700/771,668 game-specific code bytes (34.4319%); 575 assembly fallbacks (474,004 bytes). Build remains nonmatching and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. The whole-game objective remains in progress.

## Evidence hashes

- `research/func_800C5BB0_candidates.cpp`: `a0ea809ede1080a92295375b19360adf93ba77f04d8ed8f44009c6a8a8e466cd`
- `research/func_800C5BB0_candidates.ld`: `6869fbe31da6bba8b4aa02c5464e4e7f4d391e8663bd54b35dd69f97e5238942`
- `tools/verify_func_800C5BB0.py`: `20d155d1eba07190f205c788c714118474e15a4aed6b6c75f2c00e2967aca847`
- `research/func_800C5EA0_candidates.cpp`: `bbd1bd4bbf6603dd9533a4dc0c9d3d1b7fd1b471e17e28ce0508e0c8ee388e1f`
- `research/func_800C5EA0_candidates.ld`: `e15dc385f20dcc68e6c0662a0224506b7f16dace968cda822170e67e6ae47761`
- `tools/verify_func_800C5EA0.py`: `c6e1b9678dd807ff3ec200f52c1daaec24a92e264b5be8598c76ef71917471e9`
- `tools/build_original.py`: `162b4dcdcfeb7ac891e4694fe91f683220f4881614f624674e3b041089d3c730`
- `tools/build_full_game_inventory.py`: `f0a72f288932b7fe5c918d1057c4d8dbf429f3826a4208ebc3dace416b4bfc41`
- `build/research/func-800C5BB0-verification.json`: `8c98a723c3279b1cc1a8ee6cc79e8917d3fccbd699722c2b38f321bb65f8a92c`
- `build/research/func-800C5EA0-verification.json`: `8537ce073c69f40663c69525df24d76d2116c5875cbe357908d85ee61d0ae8fd`
- `build/original-build/original_recovered_all.o`: `2f2b090b696f637eeda63a58e802f18510cfcd1cc3ff291880903e1ddaf33716`
- `build/original-build/original_build_manifest.json`: `91e942645321ff91f9143dfbd78692dd51db837ccbfcbcf4a78529c71ec08b09`
- `research/FULL_GAME_PROGRESS.json`: `abbf4c39c2a55cd6be023ac5d0072ab9cb7a23bf513eccdf9fa96c055f324d28`
- `research/MERGED_DECOMP_PROGRESS.json`: `df2bcdd7c664c6bf75ccdd6b4ba21e79e9ccfd22fe0a3d937ca920efddb96f6d`

## Checkpoint file list

Changed or created: candidate source/linker files and verifier scripts for `func_800C5BB0` and `func_800C5EA0`; `tools/build_original.py`; `tools/build_full_game_inventory.py`; their generated verification reports and the relocatable original-source build outputs under `build/`; `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.json`, `research/MERGED_DECOMP_PROGRESS.md`, `NEXT_STEPS.txt`, and `WORKSPACE_STATUS.txt`. `BASELINE_MANIFEST.json` was preserved unchanged. This repository has no Git metadata, so a Git diff is unavailable; this list records the checkpoint delta.

## Next work

Return to `func_800C316C` and its `func_800BD8D0` event-instance caller. Map resource-format branches, recover the next complete path, and continue across the broader game systems and original DOL/data layout.
