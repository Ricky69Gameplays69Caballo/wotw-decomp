# Whole-game decompilation checkpoint — frontend object cleanup

## Recovery increment

Reconstructed complete 152-byte `func_800C0C90` in `research/frontend_misc_candidates.cpp`. It scans the 64-word frontend state table, and for states 2 or 3 it invokes the stop/reset services, clears that object's field at offset `0x94`, and logs its index. Thirty-two DOL comparisons cover all-active, all-state-3, inactive-only, and randomized tables; checks include service order and arguments, all object memory, table immutability, stack, and preserved registers.

The combined frontend verifier passes 1,698 cases across twenty-one routines. Shared cleanup verifier passes 8 cases. Original-source relocatable build, inventory, and 13-input reconciliation pass.

Inventory reports 1,385/2,381 routines and 272,820/771,668 game-specific bytes (32.7089%); 641 assembly fallbacks/487,300 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `9e411f9df676c40cf52db85796fa22b674c2c1da658adc59e6eb73b7f9a00a9b`
- `tools/verify_frontend_misc_init.py` — SHA-256 `c030edbc54d53d8d0777a7de3cce1d236bf3af4e7f453e1375f0636264c24602`
- `tools/build_full_game_inventory.py` — SHA-256 `5a113cc27042ed9c65efe24c0029e51c2ffe1c7799feeb4c90594f099e1d06f4`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `6480315f38ec85254c1cb95fd79de246e4561e95823d16a099fe0042b6a11e51`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `2efa70c0e2f3b769f2278e4e0a7075b5a727de558112c6c60305e517a0c452ad`
- `build/original-build/original_recovered_all.o` — SHA-256 `b2e5efd7552fb46b84c7d855b97bc5bd34bbcb03d5bdab36bace4ef053bcab35`
- `build/original-build/original_build_manifest.json` — SHA-256 `0f6ee0b11c7241188bb6c604fcef9709823cd793673f79a56bf1c3a1bc8443b3`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `dea8169a68ac36a3e28918c104d543cfffc89116d347f43a35ad8ffc3752306d`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `b014c87a044c368a6ccd2446cedef1b9cfea2b3f489cd0a66852f032bcb784e3`

## Next

1. Continue adjacent frontend helpers, especially `func_800C78F8` math behavior and nearby resource paths.
2. Continue `func_80031FBC` environment/collision paths and recover more game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

Whole-game decompilation remains active and incomplete.
