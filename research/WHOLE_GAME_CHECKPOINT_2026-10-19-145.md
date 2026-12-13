# Whole-game decompilation checkpoint — RNG float parameter wrappers

## Recovery increment

Reconstructed `func_800BFF34` (60 bytes) and `func_800BFF70` (84 bytes) in `research/frontend_misc_candidates.cpp`. Both call the diagnostic logger at `0x800C03A8` with their original format string. The first stores its input float at `0x8025971C`; the second caps values greater than the DOL constant at `0x800F8CD0` and stores the result at `0x80259718`. The second routine preserves unordered NaN values, matching the original floating-point branch.

The combined frontend verifier passes 556 pristine-DOL cases. Each wrapper has 64 cases including signed zero, values around the cap, infinities, NaNs and randomized float bit patterns. It compares logger call pointer, global output bytes, stack and ABI-preserved registers/FPRs. The same report retains current proofs for the four frontend reset/RNG routines and `func_800CFD24`; the shared-source cleanup proof was rerun and passes 8 cases.

## Build and inventory

Original-source relocatable build succeeds with 120 modules/121 artifacts. `original_recovered_all.o` SHA-256: `930016eab19f563392aeab6bba42365501fd262f37b9b907edb8c74eed4772e9`; it is not a matching DOL. Inventory and 13-input reconciliation pass. Coverage is 1,372/2,381 routines and 271,276/771,668 game-specific bytes (32.5088%); 654 assembly fallbacks/488,844 bytes and 355 SDK/runtime routines/172,972 bytes. No boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `00b3120bf662cd9d3f893df93f1f3ce35d050c3a174357c3afb16e50e79d55a3`
- `tools/verify_frontend_misc_init.py` — SHA-256 `412b8f55d8ebd9d5bf58fb4bab35c0efc0744caa1316ae4b3fad28c5752a72fe`
- `tools/build_full_game_inventory.py` — SHA-256 `9b92513df9e83845856830c99716d97e704aeb93890ad8a270cb73fcb3308697`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `a241668df446677e6cabb894b7b6702fe00b73cd4239f81f165555dee1ddfd39`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `c1f33db3405a44962f6ca3681acabab9ee467374c19ea216085f2bbd87e207c9`
- Refreshed original build, inventory, merged reconciliation, `WORKSPACE_STATUS.txt`, and `NEXT_STEPS.txt`

## Next

1. Continue the RNG setup/consumer wrappers through `0x800BFFC4–0x800C009C`, following all external logging and audio/state service boundaries.
2. Continue the nearby frontend routines and the `func_80031FBC` environment/collision branches.
3. Continue the remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
