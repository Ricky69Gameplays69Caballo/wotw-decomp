# Whole-game decompilation checkpoint — frontend object initialization

## Recovery increment

Reconstructed complete 96-byte `func_800C00FC` in `research/frontend_misc_candidates.cpp`. It initializes the global frontend object at `0x802043B0`: clears byte offset `0x13C`, zeros float fields at `0x140`, `0x144`, `0x14C`, and `0x150`, writes DOL constant `0x3C23D70A` at `0x148`, registers the object through `func_800C00A0`, then sets global flag `0x80259728` to 1.

The combined frontend verifier passes 1,058 cases across twelve routines. The 64 cases for `func_800C00FC` vary the complete initial object memory and nearby global bytes, then compare initialized fields, registration/validation calls, global flag, stack and preserved registers against pristine DOL execution. The helper implementations for validation and registration remain intercepted external boundaries. Shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory and 13-input reconciliation pass. Inventory reports 1,376/2,381 routines and 271,764/771,668 game-specific bytes (32.5720%); 650 assembly fallbacks/488,356 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `12d4a8fe85fff0875b2c991014e47dc47c03f9361fbb70f9bcaeb1be29ffde32`
- `tools/verify_frontend_misc_init.py` — SHA-256 `e4182ec76d901d36a97b881dd30d586b898225087ad0c7138cfc2c9f27f09f08`
- `tools/build_full_game_inventory.py` — SHA-256 `d66b18c97a6380b2facf88c21c0db08b8ad30a7fdf17e5f9fd8ce78e746580c8`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `b77245313068c78d6dc5b8a282d85a19c50641d3a3daac33af1e8c5533a6a7a4`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `f10d02539f90973f25a264230f72fe45fb44aa1184c066c3e25a8976199ffcd0`
- `build/original-build/original_recovered_all.o` — SHA-256 `ba5b86c2d31d08b27393569f7b5f475eaa101dbb9b2146b0ee3d1a9a2583a8f7`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `3bd9de41d8c196ce86913021f5f2e5242f50f2820cc619b5a7b6b46b9c42423f`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `3a8e7b50864305f985951c75d30a4cc4952d32463df29398842009c5296bc3ac`

## Next

1. Recover nearby frontend setup and shutdown routines after `0x800C00FC`, following DOL function boundaries and external service contracts.
2. Continue `func_80031FBC` environment/collision paths and recover additional complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
