# Whole-game decompilation checkpoint — frontend resource state helpers

## Recovery increment

Reconstructed two complete frontend routines in `research/frontend_misc_candidates.cpp`:

- `func_800C0C48` (72 bytes) clears the 64-word table at `0x80208D1C` and resets related globals, including two float fields to the DOL's `1.0f` constant. Its 64 randomized DOL comparisons cover every table byte, surrounding guard bytes, scalar globals, stack, and preserved registers.
- `func_800C0BF0` (88 bytes) builds a packed 32-bit value from resource halfwords at offsets `0x1B2` and `0x1B4`, returns whether that value is at least the threshold, and logs/returns zero for a null resource. Its 64 cases cover random packed values, equality and neighbor boundaries, null handling, logger arguments, and preserved state.

The combined frontend verifier passes 1,666 cases across twenty routines. Shared cleanup verifier passes 8 cases. Original-source relocatable build, inventory and 13-input reconciliation pass.

Inventory reports 1,384/2,381 routines and 272,668/771,668 game-specific bytes (32.6892%); 642 assembly fallbacks/487,452 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `ce5c5ce85c020aa50353df569c365ad8d5d1d30edc875b3859a6893d4fe9d0a3`
- `tools/verify_frontend_misc_init.py` — SHA-256 `efa1234c9545219451c74c5d2c6964ede9fd901306af2b07e4259bc77b61bd61`
- `tools/build_full_game_inventory.py` — SHA-256 `c7e4d7c5d80a75f1733f763381f9163dd8d122a593366848dbe0359125917d06`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `b5960f0499396121efbe70f7c36287f26e9ba80c38c675fdcfe17eedd866af3d`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `096668739b1fd92e6b3abe06b1536a35ac2fe06d3e177e37ba623f727de79786`
- `build/original-build/original_recovered_all.o` — SHA-256 `812889f8e8329dadbb44f717e8c6354e9ab717db1f830e90c38de8a67fc6867a`
- `build/original-build/original_build_manifest.json` — SHA-256 `a5a11ca9299fcc921d01efa046acd4aea456cf6afe207cdcc4999be5aa2afa3a`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `69595a0f20703e625d055365963facd4d13575fbd2d0b0b44dbe20440ee9f966`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `6891c349a3dcd5f9c3f50f3651bbd50a97667130933605cedfbbd948a27957a3`

## Next

1. Continue adjacent frontend helpers, including `func_800C0C90` lifecycle behavior and `func_800C78F8` math behavior.
2. Continue `func_80031FBC` environment/collision paths and recover more game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

Whole-game decompilation remains active and incomplete.
