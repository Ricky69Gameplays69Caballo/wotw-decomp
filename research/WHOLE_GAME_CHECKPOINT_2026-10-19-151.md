# Whole-game decompilation checkpoint — frontend shutdown dispatch

## Recovery increment

Reconstructed complete 60-byte `func_800C036C` in `research/frontend_misc_candidates.cpp`. It reads the frontend active flag at `0x80259730`; when nonzero, it calls shutdown services `func_800C5504`, `func_800C2310`, `func_800C6974`, `func_800C2FB8`, and `func_800C1D04` in that order. The service bodies remain external boundaries.

The combined frontend verifier passes 1,186 cases across fourteen routines. This routine's 32 cases exercise zero, nonzero, high-bit, and randomized flags; they compare exact service order, flag preservation, stack, and preserved GPR/FPR state against pristine DOL execution. The shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory and 13-input reconciliation pass. Inventory reports 1,378/2,381 routines and 271,932/771,668 game-specific bytes (32.5938%); 648 assembly fallbacks/488,188 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `963856f9e9228c496b8b4bc54632a6559d0cc9dfda89deb4b6c1519c54bb30cc`
- `tools/verify_frontend_misc_init.py` — SHA-256 `2ccd863e853a5ca4d246254445b06c14360a3057dd5c85658dd04f506e0f6c83`
- `tools/build_full_game_inventory.py` — SHA-256 `fd298ee4c020fa565f684d3bc07aaea7168da76c7072e6c6e6a81ae9c2adbdd8`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `70f6cbadd9d3e57a1d79ddfe225255d4a68aeedbda8a8938ea76f5ce92d3b538`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `b64b1ad45bc348e1b336bdac6ee9532e0d4e8f9cc19db2eca64a2291e60a0426`
- `build/original-build/original_recovered_all.o` — SHA-256 `fd990f815c871aab8290f36c67fe8696b718c805b4848355fff85847810aba11`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `0eb7a51bc8cd9337272165f4c6109c81954394ad012c55b9190626418318bed5`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `7b6afc0a832f646c62cdee01ccfb6a8cbeb126d47c05ff3c43802648d3af4ed6`

## Next

1. Continue adjacent frontend lifecycle helpers, distinguishing complete local behavior from service boundaries.
2. Continue `func_80031FBC` environment/collision paths and recover additional complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
