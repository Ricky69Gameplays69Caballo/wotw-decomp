# Whole-Game Decompilation Checkpoint 210 — 2026-10-19

## Completed

Expanded scene-rendering recovery with the 104-byte `func_800B1950`: it allocates a 32-byte-aligned scratch buffer, clears it through the original DOL memory-clear routine, and resets two associated state words. Differential verification passed 40 size/address cases; it compared the allocation call, cleared buffer bytes, global writes, stack and callee-saved registers.

Also corrected the interpretation of `func_800B1038`: the 108-byte routine dispatches populated renderer records to `PSR_ClipAndAddObjectToRenderList` and resets the submitted count. It does not perform resource cleanup. Its DOL differential passed 129 count/pointer contexts and exercised 1,707 dispatches, comparing call order and arguments, count reset, stack and callee-saved registers. The callee body remains independently unresolved and was intercepted at the same boundary in both runs.

The pool initializer and allocator remain verified in the same module: `func_800AEBD4` (76 bytes; 40 cases) and `func_800AEC50` (92 bytes; 592 cases). The original-source relocatable build succeeded, inventory refresh recognized all routines, and 13-input reconciliation passed.

## Whole-game inventory

- Catalogued routines: 2384
- Complete verified routines: 1427 (278,252 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 257,836 / 771,668 bytes (33.4128%)
- Assembly fallback: 602 routines / 481,868 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/renderer_pool_candidates.cpp`: `d008acc85b277b184d1e36c5d6009674a460c5df1b833d93a66097afbeb9f995`
- `research/renderer_pool_candidates.ld`: `d37b602bd4000a90318dcebaedbf80fdbe6a7790c01a525326da0e9156768bc9`
- `tools/verify_renderer_pool_candidates.py`: `744a76a4ba23b738fe264800bbc628c5b9613d3b9503c9c3ccf55c79227bbd44`
- `research/renderer_registry_candidates.cpp`: `2742b424294dca77b64d6a472bb2802d077e8ffea0367f338fc628a0e91a7043`
- `research/renderer_registry_candidates.ld`: `12a363d15cafec20d79e2c11806fece7e31be32e708b5b118762154e2a940014`
- `tools/verify_renderer_registry_candidates.py`: `d8e34412d874318a0de3c8fe0269cc637b4b627dfddb60919ffd5afb715050c2`
- `tools/build_original.py`: `9bab7a7b225e0d8bbf167fce9258c379985aef96fedc810cddedc1e59a95e564`
- `tools/build_full_game_inventory.py`: `00ee788c594ddc36f93f6b11ba327897a2e05690110d0d688ab60a0a97c8dfe7`
- `build/research/renderer-pool-candidates-verification.json`: `ccb1d58fdf34f59669f3a4096423d75802489b89e483b57789ceec6dd0052bdf`
- `build/research/renderer-registry-candidates-verification.json`: `0f9361d24120e20e8b01be47db25899acad0c738d001dfa18564b9077879322a`
- `build/original-build/original_build_manifest.json`: `528f87a5f2ec72b3ec3d0b2d46a940805c5252fa4da4c3e1ea78337e9485b554`
- `research/FULL_GAME_PROGRESS.json`: `987ce1b64d642cf7332c24727d46888358a7df74f19c977730f4fe0feeb7874e`
- `research/FULL_GAME_PROGRESS.md`: `53f047d39d22bbe848e6e37103079207a0618bef3e322ad229bf359b2ccba33f`
- `research/MERGED_DECOMP_PROGRESS.json`: `3126bba878604ab837b2bf367921552fca5cafa69a0017733a386cd3deb476c4`
- `research/MERGED_DECOMP_PROGRESS.md`: `667935e512b6902fc64dc75bc5817ffce45cd49511887879db5cc2ff0c6f363d`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue broad whole-game recovery. The principal gaps remain the combat reaction/damage/event paths, scene/rendering routines, collision/movement callers, engine, arenas, frontend, audio, runtime, and matching build/layout.
