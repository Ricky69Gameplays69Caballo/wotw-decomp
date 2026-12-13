# Whole-game decompilation checkpoint 170 — 2026-10-19

## Recovery increment

Added a readable state-8/13 component update path in `research/environment_state8_13_path.cpp`. It decrements the object timer by four with a zero floor; zero dispatches the verified deactivation helper, while nonzero selects the component count from subobject byte `0x80` or `0x81`, then updates six 12-byte-stride float arrays and clamps the first accumulator to the original lower limit. The full original-DOL 50-object loop differential passes 4,576 cases across all object slots, both states, timer boundaries, component counts 0-12, both count-field offsets, varied float inputs, multiple active objects, complete environment memory, preserved GPR/FPR state, and stack. DeactivateObject is intercepted as a dependency; its internal side effects remain outside this path claim.

All 16 inventoried CEnvironment path segments are current and verified. They remain partial path evidence, with no full routine or byte coverage credit. Original-source build succeeds; inventory and 13-input reconciliation pass. Whole-game inventory remains 1,396/2,381 verified routines, 275,080/771,668 game-specific bytes (33.0018%), 630 assembly fallbacks/485,040 B, and 355 SDK/runtime routines/172,972 B.

The build output is a relocatable source object, not a matching DOL. No boot/play validation was run. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state8_13_path.cpp` — `1c7f2e33dca58a10126812e0144e2d8f7038abfd439c59487f6d1cfaf14eb77f`
- `research/environment_state8_13_path.ld` — `ef4c7cb582f6fe9e5c04c8a5f678f09ad35b68907ac6a8ca2b97b411eb52226b`
- `tools/verify_environment_state8_13_components_path.py` — `4b71adb6569ed18f0c83b37927b36edd50e7286c3da55a7c157c2f41e64984b2`
- `tools/build_original.py` — `e7a912d836a0b01764d60ad77b399637df5479b1b55df0eaaca0158db50808b9`
- `tools/build_full_game_inventory.py` — `3ab1a47833bb85e5f46d77e61ba4316639375f0d9dd46ee74e6d979ebb5f3bce`
- `build/research/environment-state8-13-components-path-verification.json` — `6327fa5b896bdfcd3349cf5e234e5a2dc15bcdd61393ea604554f0d271d283c6`
- `build/original-build/original_recovered_all.o` — `d3535a82fd2eb55b4c304d457ce0bd610bcb1f57a86f0ee490ba62318e1f3685`
- `build/original-build/original_build_manifest.json` — `5a4f8be5d21ac93cb60fb848d42361fcabd4cdd0454f97afee27c843b4949946`
- `research/FULL_GAME_PROGRESS.json` — `4f4f6963caf7eb5d70489149ac53e9386c90a757354c123496bdb0538290a1d9`
- `research/MERGED_DECOMP_PROGRESS.md` — `637a430c57c9d080a5206ca641bfb53fe84040ebf56cc44033b7745374e0f527`

## Changed paths relative to preserved baseline

- `research/environment_state8_13_path.cpp`, `research/environment_state8_13_path.ld`
- `tools/verify_environment_state8_13_components_path.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state8-13-components-path-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue remaining unverified `func_80031FBC` branches, especially the large state-5 effect/explosion logic and state-6 shadow path, then consolidate verified path segments toward a complete readable parent routine. Keep expanding recovery across all other game systems and pursue binary matching independently.

Whole-game decompilation remains active and incomplete.
