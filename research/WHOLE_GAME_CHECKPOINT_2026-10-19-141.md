# Whole-game decompilation checkpoint — frontend reset routine

## Recovery increment

Reconstructed `func_800BCF60` as a complete 60-byte frontend routine in `research/frontend_misc_candidates.cpp`. It clears the 0x800-byte temporary record block at `0x801FC3A0` and clears the state word at `0x80259F34`. The frontend misc verifier now covers both this routine and `func_800CFD24`: 32 randomized reset cases plus 12 setup cases pass against pristine-DOL execution. The comparison includes full target memory ranges, ABI-preserved GPRs/FPRs, stack and helper order for `func_800CFD24`.

The shared frontend source also contains `func_800CFD58`; its current 8-case cleanup verifier was rerun after the source change. All three frontend routines now have current hash-bound evidence. The canonical inventory credits the new full routine and retains its previous credit for the cleanup routine.

## Build and inventory

Original-source relocatable build succeeds with 120 modules/121 artifacts. `original_recovered_all.o` SHA-256: `080a2fab4cb2d766f8e273f345cde3588433ec9f8a71b0a2b5f01bac6d68c973`; it is not a matching DOL. Inventory and 13-input reconciliation pass. Coverage is now 1,366/2,381 routines and 270,512/771,668 game-specific bytes (32.4098%); 660 assembly fallbacks/489,608 bytes and 355 SDK/runtime routines/172,972 bytes. No boot/play validation was run. The environment path evidence from checkpoint 140 remains current because its candidate source was not modified in this increment.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `a0aa0cabe1870acabd07939be00f2b8fccba3a7c6bf2b3a402ebf12f2bf9d5627`
- `tools/verify_frontend_misc_init.py` — SHA-256 `8521983a13ed333769480e757342ffde13701bd1934d7296ce321e025f894a13`
- `tools/verify_frontend_misc_cleanup.py` — SHA-256 `947f7466884b2d05f69726cd717a8c0e527e1dad98550315fdeef150010e489a`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `ba3ff294af450d1f592500f3c5320be721f2673c1f00dc880d951cda39e10e12`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `f79f1e65b5b4ae1d0e9f7dd1664f6b525cd2268df477c5c054c297fc89cba1db`
- `tools/build_full_game_inventory.py`; refreshed inventory and reconciliation output; `WORKSPACE_STATUS.txt`; `NEXT_STEPS.txt`

## Next

1. Continue converting small complete frontend and engine routines while tracking their callers and shared data dependencies.
2. Resume `func_80031FBC` state-3 subtype branches and the broader environment/collision fallback.
3. Continue the remaining game-owned assembly fallbacks across player/combat, arena logic, frontend and audio/runtime; pursue DOL matching separately.

The whole-game decompilation remains active and incomplete.
