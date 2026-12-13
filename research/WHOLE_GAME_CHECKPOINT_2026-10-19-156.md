# Whole-game decompilation checkpoint — frontend state reset

## Recovery increment

Reconstructed complete 72-byte `func_800C0C48` in `research/frontend_misc_candidates.cpp`. The routine clears its 64-word table at `0x80208D1C`, resets the related state globals, and writes the DOL's `1.0f` constant to the two float state fields. The 64 randomized DOL comparisons verify all 256 table bytes, surrounding guard bytes, scalar globals, stack, and preserved registers. The combined frontend verifier passes 1,602 cases across nineteen routines; the shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory, and 13-input reconciliation pass. Inventory reports 1,383/2,381 routines and 272,580/771,668 game-specific bytes (32.6778%); 643 assembly fallbacks/487,540 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `6964f3f080a5f7537347515dfff0d791956926fee8bba128d16c994d1370304e`
- `tools/verify_frontend_misc_init.py` — SHA-256 `e22a437794476b9057cb5f062e1201a33e5d9dbfb4585e81c7fb85d51afb811a`
- `tools/build_full_game_inventory.py` — SHA-256 `53ab31da9e09846f6dc629f0194913dd50250c22198659ec997e9df9637efa1f`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `b1a09353d456e6c9c4bcefe553dc6a70f1c4c464f9dd5f87f9df4a213ebf8c61`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `93aff11c58384626fce4156a1ae8b431fd8663e0a2a07ad3ea4c5ea884879594`
- `build/original-build/original_recovered_all.o` — SHA-256 `dec3cb1b47cc4b974a04a646d99d4a2fa975963054033a0af9c44a8a23ae2d2c`
- `build/original-build/original_build_manifest.json` — SHA-256 `90b42486d6d8b2bc1857e83af8270fcd67b7446fecf2684b2d380242697ee6c5`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `5e3a766df18f523d2f9c57801e020e9d7f5a239c0b70ea5f256cc54aee1bbe90`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `1b5477c99f34a960f3a480ee6176e01de3099a901fbb8ac030cd8dc3fd19a05a`

## Next

1. Continue adjacent frontend routines and investigate `func_800C78F8` numeric behavior.
2. Continue `func_80031FBC` environment/collision paths and recover more game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

Whole-game decompilation remains active and incomplete.
