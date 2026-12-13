# Whole-game decompilation checkpoint — frontend RNG mode router

## Recovery increment

Reconstructed the complete 220-byte `func_800BFFC4` in `research/frontend_misc_candidates.cpp`. It logs the mode, updates the frontend mode global, and dispatches configuration/selection services for modes 0 through 6. Modes outside that signed range only log and return. The verifier exercises 391 mode inputs, including all byte values, signed boundary cases, and randomized 32-bit values; logger pointer, ordered service calls/arguments, state bytes, and ABI state are compared against pristine DOL execution.

The combined frontend verifier passes 947 cases across nine routines, including this mode router; the shared frontend cleanup verifier passes 8 cases. Original-source relocatable build, inventory and 13-input reconciliation pass. Whole-function coverage is 1,373/2,381 routines and 271,496/771,668 game-specific bytes (32.5373%); 653 assembly fallbacks/488,624 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `0c097a0608def223fb6c269bc73def4a85e4ac7c6fb6827b66188dea1477e61b`
- `tools/verify_frontend_misc_init.py` — SHA-256 `78183dcfed3004f78a065f60181f2586dd54976eff390c979687971a2336fcb0`
- `tools/build_full_game_inventory.py` — SHA-256 `aefc40c6449046cd866ae931e09750901418374cfa971b403d15d032e4754533`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `a057a88b76b7a08bf51c72216579b612ee897e21a9c3238343e985412329c8a0`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `159d8dca672eb5e27766fd3ce1dd293414998b548eb111f2db03836f632d3ea4`
- `build/original-build/original_recovered_all.o` — SHA-256 `11d9830b6ea024ef9a280295da58c27a65f7668742aefce5bf48bb21aadfafdf`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `509b56e4bc9daf4082ad1edd6ad400f57dfdf1f04199367b3b24c279e383db39`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `d4371ee537d08d4f2f0508094b182ac7dc8464722da43dceac70397b5a934d5a`

## Next

1. Continue with `func_800C00A0` (size bounded by the following entry) and nearby frontend helpers, verifying each whole routine against the pristine DOL.
2. Continue the `func_80031FBC` environment/collision paths and recover additional complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
