# Whole-game checkpoint 236 — renderer resource cleanup path

Recovered and integrated three renderer resource routines: `func_800C5480` (132 bytes), `func_800C5504` (140 bytes), and `func_800C5AEC` (196 bytes). Together they initialize resource records, sweep all 64 slots to dispatch cleanup, and update the renderer time fields for associated objects.

Differential evidence: `func_800C5480` passed 96 pristine-DOL cases; `func_800C5504` passed 120 cases spanning empty, dense, alternating, boundary-slot, and deterministic random tables; `func_800C5AEC` passed 176 cases covering active/inactive records, renderer IDs, clamp boundaries, C0E60 threshold neighbors, infinities, NaN, and varied scale values. The `func_800C5504` verifier intercepted `func_800C5AEC`/`func_800C5BB0` at call boundaries; `func_800C5AEC` executed pristine-DOL `func_800C0E60` and `func_800C5A8C` directly. The sweep helper internals and the larger resolver/initializer paths remain unfinished.

The original-source relocatable build passed. Inventory refresh and 13-input reconciliation passed. Inventory is 1,453/2,385 catalogued functions; 284,952 verified bytes including 20,416 SDK/runtime bytes; 264,536/771,668 game-specific code bytes (34.2811%); 577 assembly fallbacks (475,168 bytes). The build remains nonmatching and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Overall whole-game recovery remains in progress.

## Evidence hashes

- `research/func_800C5480_candidates.cpp`: `0d51df3250d5c9ea42f81a622e687c8d8c2289c93f71911b14a39480909e5899`
- `research/func_800C5480_candidates.ld`: `bbac5fc8da6b80a20c90fd80de807de6a57db40f079e952cac6c3c5247000e2d`
- `tools/verify_func_800C5480.py`: `0fb8afb8759a93534951aac088992ae470137a39cdc5e90bf6ac3d23c15edb6b`
- `research/func_800C5504_candidates.cpp`: `676c3a4f836e665c9174af766b54b336e256a27490b4ccb583374aa5382bc157`
- `research/func_800C5504_candidates.ld`: `caf4a1f0c75ed7dae15e4c130e9bee56d50baebcbf8ba36a1c6ae10694a7de86`
- `tools/verify_func_800C5504.py`: `3c54efacd244a80e669e92d4f3cfc550b8b8d5dc2a8385e7103a22529da6a90f`
- `research/func_800C5AEC_candidates.cpp`: `c931eaa79523089bbfdf5a7394086d0643116b1139a40c6c6d04f4e2934bcc68`
- `research/func_800C5AEC_candidates.ld`: `3233d994d4a0ff95a21404cf2742292048478ae79b85c05f5d6bb338c1409de7`
- `tools/verify_func_800C5AEC.py`: `9dbb0925e810b6d36b0782d044ba5b4277bb29504581a3a52f916bb9fbe93c94`
- `tools/build_original.py`: `0f6fc53b2a1851b9cb259ee96c48f806071da349d7f3a306bccbd165f8275adb`
- `tools/build_full_game_inventory.py`: `44074fcb7d89d541d6fb69ebb135eb8b77f9dda5de712f69830782d1d5e4fe88`
- `build/research/func-800C5480-verification.json`: `d9ffb98ed6448895f3c4b8a5d5fef60839844213ae74f48055b80f6e95d014f4`
- `build/research/func-800C5504-verification.json`: `8fddce5da6fc9601eda7a2df3bd6b8302faee04a970c53f0be9d7c7ed2b249e7`
- `build/research/func-800C5AEC-verification.json`: `ae22de0a2d42255d7d0813db4eb3c83a77472d450546a71e3401ae6fc5f87c24`
- `build/original-build/original_recovered_all.o`: `442e91537996e5ab679f63eed7bb688c709937d44b4029f5410b982046b432e1`
- `build/original-build/original_build_manifest.json`: `2dea2c00c0d7f6c1e8db61da3302b695f86e1b466a79307deddaf4c265d711e3`
- `research/FULL_GAME_PROGRESS.json`: `cd022dd99dfd4770e0e926613f68e76f3879a24ae9c4ab666a39a09ea58aa15e`
- `research/MERGED_DECOMP_PROGRESS.json`: `0627a3bd3e02c6535a31604bf4b70068b1640abb5408f87e8f5623915c7547d0`

## Checkpoint file list

Changed or created: the three candidate `.cpp` files and matching linker scripts under `research/`; three verifier scripts under `tools/`; `tools/build_original.py`; `tools/build_full_game_inventory.py`; the corresponding three generated verification reports and relocatable original-source build products under `build/`; `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.json`, `research/MERGED_DECOMP_PROGRESS.md`, `NEXT_STEPS.txt`, and `WORKSPACE_STATUS.txt`. `BASELINE_MANIFEST.json` was preserved unchanged. This repository has no Git metadata, so a Git diff is unavailable; this list records the checkpoint delta.

## Next work

Continue the event renderer resource path by decompiling the second cleanup helper `func_800C5BB0`, then return to the large multi-format dispatcher `func_800C316C` and caller `func_800BD8D0`. Keep broad whole-game source recovery and original binary/data layout work active.
