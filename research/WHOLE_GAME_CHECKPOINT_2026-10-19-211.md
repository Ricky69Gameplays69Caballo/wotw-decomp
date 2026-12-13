# Whole-Game Decompilation Checkpoint 211 — 2026-10-19

## Completed

Added a readable candidate for the entry admission block in `PSR_ClipAndAddObjectToRenderList` (DOL `0x800B8B78` through continuation `0x800B8BD8` or reject epilogue `0x800B8D20`). It checks the render-enabled global and existing child flag, then conditionally calls the clip-check helper.

Differential verification passed 96 pristine-DOL scenarios across render-enable values, null/non-null child pointers, child flags and clip-check results. The verifier compares the original control-flow endpoint and clip-check call argument; the helper is intercepted identically. Inventory records this as path-level evidence with zero routine or byte coverage credit. The complete 460-byte `PSR_ClipAndAddObjectToRenderList` remains assembly-backed.

Original-source build and 13-input progress reconciliation passed.

## Whole-game inventory

- Catalogued routines: 2384
- Complete verified routines: 1427 (278,252 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 257,836 / 771,668 bytes (33.4128%)
- Assembly fallback: 602 routines / 481,868 bytes
- Path-level entry status: `verified_path_segment`; cases: 96; function and byte credit: none
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/renderer_clip_admission_path.cpp`: `2fda45d72544e3e28932617f596b13feb5692902e8f285a39c9c1e93c9f9b1fa`
- `research/renderer_clip_admission_path.ld`: `a7c4825c321e5accc437ed50cf80bed68494c372278e210e797db18c274b6feb`
- `tools/verify_renderer_clip_admission_path.py`: `023838f2928a5b18be1f1fa494aa77ac5006acb5f33d8a867ab3d415371d3c41`
- `tools/build_original.py`: `1d388c0dbcfa27cdd4fe0923017305df7681c691b52d11b867b97504bb84fb85`
- `tools/build_full_game_inventory.py`: `080d076ec6944cb76ec028d7440454ed44dea1508246a954a02292966277b0fd`
- `build/research/renderer-clip-admission-path-verification.json`: `1db30b2673b13624101d444bee98e13ec02903f9d351f33f61dfdf3bb20d4355`
- `build/original-build/original_build_manifest.json`: `28ee028f35bcab7d1db6d762fca6cc3dcfc1f198ef6979bebf4873d6955f8e41`
- `research/FULL_GAME_PROGRESS.json`: `f9591b5fdec9cc8c057e5033d191f9064f8401a83e4932fb49da5d433b0e8dc3`
- `research/FULL_GAME_PROGRESS.md`: `4987b8ce2dfa51ce1f743007a85ff4b261ad8d19891887f8d3ae5b6947ef402b`
- `research/MERGED_DECOMP_PROGRESS.json`: `8efa7f9975c06a7756e518821761c2c536afc99bb6e388a55a3035ab98a8963b`
- `research/MERGED_DECOMP_PROGRESS.md`: `f690495fda567b81241cf30cb6a0e52f7282f2df451fdee3714901504a2cfdfb`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue the full-game backlog. Extend the render-list candidate into later branches only with realistic renderer globals and caller state; keep separate progress moving across combat, collision/movement, engine, arenas, frontend, audio, scene/rendering and matching build/layout.
