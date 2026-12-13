# Whole-game decompilation checkpoint — frontend pending-reset dispatch

## Recovery increment

Reconstructed `func_800BFCC8` as a complete 60-byte frontend routine in `research/frontend_misc_candidates.cpp`. It checks the pending word at `0x802583FC`; when nonzero it clears the word and calls `func_800C15E8`. Its 64-case differential verification exercises zero and nonzero values, compares the adjacent word and cleared flag, records whether the dependency is called, and compares stack plus ABI-preserved registers/FPRs. The helper body is intercepted at entry and remains an external dependency.

The shared frontend init verifier now covers `func_800CFD24`, `func_800BCF60` and `func_800BFCC8` in 108 total cases. Because the source file is shared, `func_800CFD58` cleanup verification was rerun and passes 8 cases. All four integrated frontend routines have current source/ELF-bound reports.

## Build and inventory

Original-source relocatable build succeeds with 120 modules/121 artifacts. `original_recovered_all.o` SHA-256: `bb21fb51fd55045b565d0b1d84cf93c9ebfcb6a34609f825710f5b6af72e2c34`; it is not a matching DOL. Inventory and 13-input reconciliation pass. Coverage is 1,367/2,381 routines and 270,572/771,668 game-specific bytes (32.4176%); 659 assembly fallbacks/489,548 bytes and 355 SDK/runtime routines/172,972 bytes. No boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `6c74dca0da932f10cd22bdda05ba7d3a6fc1761fcec489c0182b444680db394f`
- `tools/verify_frontend_misc_init.py` — SHA-256 `35d69e8f7e8bf5ec8ed01d3662de0bdfb8c70fbac9fb8186563ff3682355bdd3`
- `tools/build_full_game_inventory.py` — SHA-256 `cb4038725ba0f1a05c587f41a844ead6d77cfe21454dab3a5a6a1979ff5638ca`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `1542cd0ea1bc55b1ac595e67dd674dec2548065a481ee7bb483f248497c0ceb6`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `31575ed9ebc08b0a339d9b567c8f231bdb385ca10ebc717328c25eed56429fa5`
- Inventory, merged reconciliation, `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt` refreshed

## Next

1. Continue complete frontend routine recovery from nearby fallbacks and audit routine size/entry boundaries against the original DOL.
2. Resume `func_80031FBC` state-3 subtype and remaining object-state branches; expand caller and data-layout evidence.
3. Continue the broader game-owned assembly fallback backlog across collision, player/combat, arena logic, frontend and audio/runtime, then pursue executable matching.

The whole-game decompilation remains active and incomplete.
