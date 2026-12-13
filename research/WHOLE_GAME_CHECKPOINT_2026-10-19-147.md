# Whole-game decompilation checkpoint — frontend resource registration wrapper

## Recovery increment

Reconstructed complete 92-byte `func_800C00A0` in `research/frontend_misc_candidates.cpp`. It skips validation for a null handle; for non-null handles it calls `func_800CD99C`, logs `0x800F8D44` if validation returns zero, and always registers callback `0x800CDA54` with the original handle through `func_800CAA38`.

The combined frontend verifier passes 962 cases across ten routines, including 15 null/non-null handle and validator-result combinations for this wrapper. It compares validation/logging/registration call order and arguments, stack and preserved GPR/FPR state against pristine DOL execution. External helper internals are intercepted and remain outside this routine's claim. The shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory and 13-input reconciliation pass. Whole-function coverage is 1,373/2,381 routines and 271,492/771,668 game-specific bytes (32.5368%); 652 assembly fallbacks/488,532 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `e80ba98b516d3828e6ffe87cada9584b2c3177bc93a0314f078ee5b2bde31670`
- `tools/verify_frontend_misc_init.py` — SHA-256 `7bc0d92b538bad7ee17a6f0f9ad84f357012a0e6d9288f37badb011e379d1272`
- `tools/build_full_game_inventory.py` — SHA-256 `5246fd7b3b2242885b2d76ae520e9d84fcf26c1545c1e659e49953469b2899e1`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `ab6d1713d24f0568af273a5c3bf83c0e50dfe80d97543d6cfaaa929ebd7a3734`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `73ee6fac67d12ac31f5da8e68c4ba0ce25ec3f93d3abecbee68b67a1258cc8aa`
- `build/original-build/original_recovered_all.o` — SHA-256 `21d0ec6b128ab49315c4d85e3cdf448ab14469a1adaf07d735155a451e744a0b`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `e2beb4b6381053c11f3f9ad1e28886a88ba8c32026b29cd44fcfb6c1c6de1c1a`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `fbf78f62bfc86756063db6b51af82a8128f72c5fe638a6abb049e039e2e70b40`

## Next

1. Continue recovering nearby frontend routines after `0x800C00A0`, verifying complete DOL-bounded bodies.
2. Continue the `func_80031FBC` environment/collision paths and recover additional complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.

