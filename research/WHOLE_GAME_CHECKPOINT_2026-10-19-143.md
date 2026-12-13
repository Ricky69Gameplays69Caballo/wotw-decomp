# Whole-game decompilation checkpoint — frontend RNG state initialization

## Recovery increment

Reconstructed `func_800BFD04` as a complete 64-byte routine in `research/frontend_misc_candidates.cpp`. It forces the incoming seed's low bit on, stores it as state word 0 at `0x80258930`, clears the stream index at `0x80259714`, then fills words 1–623 with repeated 32-bit multiplication by 69,069. It returns the final state word in `r3`.

The verifier passes 128 pristine-DOL cases. It compares all 624 generated state words, a seeded 16-byte guard after the state array, the index and adjacent memory, return value, stack and ABI-preserved registers/FPRs. The frontend init report now covers four full routines in 236 cases; the shared-source cleanup verifier was rerun and passes 8 cases. The pending-reset dependency remains intercepted and attributed only to `func_800BFCC8`.

## Build and inventory

Original-source relocatable build succeeds with 120 modules/121 artifacts. `original_recovered_all.o` SHA-256: `e3e1a7223aa0a7f20b73deb28c06ade6a38108c818a59ef9f81c945f58c95b8e`; it is not a matching DOL. Inventory and 13-input reconciliation pass. Coverage is 1,368/2,381 routines and 270,636/771,668 game-specific bytes (32.4259%); 658 assembly fallbacks/489,484 bytes and 355 SDK/runtime routines/172,972 bytes. No boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `7b70e2c628b1a2a25e6fe6ede07a0c9947de26b1ced37ee077f4bba19ff01b4c`
- `tools/verify_frontend_misc_init.py` — SHA-256 `440075ac151198420b266c510d3eec3aa7198a76f6f114b9d843c87d9d031b71`
- `tools/build_full_game_inventory.py` — SHA-256 `348d2658152f813e3aa57fcc0c397268d6ee429dd49ad174cd99324f192db41b`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `4f4803b50b778a7414e996423be08da1d6bc01f59aa21e3a6a96c87e20890469`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `18d148509a0b1a7ea5ba3ebb6ba5cccdd2ab8ba56f3835c82aee88cd82d870d1d` (recorded as the actual file hash)
- Refreshed original build, inventory, merged reconciliation, `WORKSPACE_STATUS.txt`, and `NEXT_STEPS.txt`

## Next

1. Recover adjacent complete frontend routines that can be verified without relying on unresolved behavior; continue into the RNG stream consumer when its state transitions and exhaustion boundary are mapped.
2. Resume `func_80031FBC` state-3 subtype and remaining object-state branches with broader caller/data-layout evidence.
3. Continue all game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime, then pursue executable matching.

The whole-game decompilation remains active and incomplete.

