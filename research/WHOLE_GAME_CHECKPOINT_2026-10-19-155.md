# Whole-game decompilation checkpoint — frontend float conversion wrapper

## Recovery increment

Reconstructed complete 92-byte `func_800C0E60` in `research/frontend_misc_candidates.cpp`. It returns the fixed sentinel `-10000` when the input is below the DOL's float32 threshold `0.02f`. At or above the threshold (including unordered NaN comparisons), it calls the still assembly-backed `func_800C78F8`, multiplies the result sequentially by 20 and 100 in double precision, then truncates toward zero to return an integer.

The combined frontend verifier passes 1,538 cases across eighteen routines. This wrapper's 128 cases cover signed zeros, exact threshold neighbors, representative magnitudes, infinities, NaN, and randomized values. Return value, stack, and preserved registers match pristine DOL execution. The helper body remains an external DOL dependency. Shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory and 13-input reconciliation pass. Inventory reports 1,382/2,381 routines and 272,508/771,668 game-specific bytes (32.6685%); 644 assembly fallbacks/487,612 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `eda9ec9b60f7569ec156ced8c8387d26ebee20b49ab1937820e2139581f07a06`
- `tools/verify_frontend_misc_init.py` — SHA-256 `f96c259eacf1c80473382dc86b793b7596bd434849342da0663cef5981353556`
- `tools/build_full_game_inventory.py` — SHA-256 `28e6f3aa5395b4bee7e1cbed8c9d1a9e3dc8739d1a75c194ed1182658be9a6d7`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `ab09a0f24c448231f6a210e8df20f147ed73435e747acfef4b5ab0581a675ce8`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `e45ee590b5146f6e384c72134064e0a58f17194a5a309d4039f860988a85a228`
- `build/original-build/original_recovered_all.o` — SHA-256 `8b3a4fa45c68e6d4210d1c6ed0b26af3674002b6cb8c4e07cf1fddf9dc1dd407`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `2dd5b1e46f45e71bd16162b91dd3472c544e216ba8ee0787fdf7106d4684db69`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `43977a582a5f271b2c4db2ee689141d62dc9d9465ffa9dc2c581ae161e1acff2`

## Next

1. Recover adjacent frontend math/resource helpers, including assembly-backed `func_800C78F8` where its numeric behavior can be validated.
2. Continue `func_80031FBC` environment/collision paths and recover additional complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
