# Whole-game checkpoint 235 — renderer resource record initialization

Recovered and integrated `func_800C5480` (132 bytes), the renderer resource record initializer used by the resource resolver and event-instance renderer setup. The readable C candidate writes the verified sentinel, float defaults, flags, and counters while preserving the opaque word at `+0x10`. Its verifier passed 96 pristine-DOL cases with randomized surrounding memory and ABI state; it compared the complete 0x80-byte target region, including guard bytes, callee-saved registers, stack, and return address. No dependencies were intercepted.

The original-source relocatable build passed. Inventory refresh and 13-input reconciliation passed. Coverage is 1,451/2,385 catalogued functions; 284,616 verified bytes including 20,416 SDK/runtime bytes; 264,200/771,668 game-specific code bytes (34.2375%); 579 assembly fallbacks (475,504 bytes). The bundle remains nonmatching, and no boot/play validation was performed. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Whole-game recovery remains unfinished.

## Evidence hashes

- `research/func_800C5480_candidates.cpp`: `0d51df3250d5c9ea42f81a622e687c8d8c2289c93f71911b14a39480909e5899`
- `research/func_800C5480_candidates.ld`: `bbac5fc8da6b80a20c90fd80de807de6a57db40f079e952cac6c3c5247000e2d`
- `tools/verify_func_800C5480.py`: `0fb8afb8759a93534951aac088992ae470137a39cdc5e90bf6ac3d23c15edb6b`
- `tools/build_original.py`: `70a74c3317cd6fcb2e8a0524f37ab96d6fc314fa376e9fb9e6b4972cd06dc4b6`
- `tools/build_full_game_inventory.py`: `8772329b5a3e70d8e10dace0725c5cb23b8335dce9b946a08166906c24b4399d`
- `build/research/func-800C5480-verification.json`: `d9ffb98ed6448895f3c4b8a5d5fef60839844213ae74f48055b80f6e95d014f4`
- `build/original-build/original_recovered_all.o`: `4577d1618834644c3dda20278ab48d7f43c9acfed1f95f328df431bfeb438d76`
- `build/original-build/original_build_manifest.json`: `4269ee7f348adc0f92f732c0fc418c19b946a55ca1bf64a96b788ad774234e5f`
- `research/FULL_GAME_PROGRESS.json`: `777a3d05ca1f4b2caede46ed5f75f91eb0065a938fad897247ab59932c460b9e`
- `research/MERGED_DECOMP_PROGRESS.json`: `cb87170c2d282f9bf4bb9dddc5f6f9e22b555d30c33ded026f5f11783bf62198`

## Checkpoint file list

Changed or created: `research/func_800C5480_candidates.cpp`, `research/func_800C5480_candidates.ld`, `tools/verify_func_800C5480.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`, `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.json`, `research/MERGED_DECOMP_PROGRESS.md`, `NEXT_STEPS.txt`, and `WORKSPACE_STATUS.txt`. The generated verification report and relocatable build outputs are under `build/`. `BASELINE_MANIFEST.json` was preserved unchanged. This repository path has no Git metadata, so a Git diff is unavailable; the list above records the checkpoint delta.

## Next work

Continue `func_800BD8D0` (2,464 bytes) through remaining resource and renderer paths. Map `func_800C316C` format branches and validate its event-instance callers; then resume work across other unblocked game subsystems and binary/data layout.
