# Whole-game decompilation checkpoint — frontend conditional notification

## Recovery increment

Reconstructed complete 80-byte `func_800C015C` in `research/frontend_misc_candidates.cpp`. It logs the fixed frontend object address (`0x802043B0`) with format string `0x800F8D80`, then calls `func_800CDA08(object)` when the initialization flag at `0x8025973C` is nonzero. The logger and notification helper were intercepted at their DOL entries; their internals remain outside this routine's claim.

The combined frontend differential verifier passes 994 cases across eleven routines. For `func_800C015C`, 32 flag cases verify logger arguments, conditional call order/argument, preserved flag, stack and ABI-preserved registers against pristine DOL execution. The resource-registration routine `func_800C00A0` contributes 15 cases. The shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory and 13-input reconciliation pass. Inventory reports 1,375/2,381 routines and 271,668/771,668 game-specific bytes (32.5596%); 651 assembly fallbacks/488,452 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `26c53167d3c2ea5a657d82e9168ce870de17e9f6749d43df929be8044c9d4495`
- `tools/verify_frontend_misc_init.py` — SHA-256 `7bf8608abdaf91d957c01c5ebb9489e10e3f6eb1c79c48937ee84da6ad8bdff3`
- `tools/build_full_game_inventory.py` — SHA-256 `12d8f4446386ff922d3706c6461b348dc8a8a5bea4a7ecb24eeefa57898e73aa`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `ef69bb4dc7b940d9b03debeccc54f44dfff5a017adadab7b00ee6677d14f9990`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `697ada6c9e14acc6e525790f1daed065a1c4bdf8034366126e2c98001ff56c16`
- `build/original-build/original_recovered_all.o` — SHA-256 `f302e720dbc8e84415bc22f8a1b7aff57e6bbd179a0c522ef54d3ab33cad0dde`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `410ccd6b54513b9ab8a92a06f2650d3e6242831a493ab43e37b3d6e950b2f7a3`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `00651a86a9eb4021ed906f26bf9cd5100cb01f56f3d7d921d83a1dbb0c845b06`

## Next

1. Recover nearby frontend setup and shutdown routines after `0x800C015C`, following the DOL function boundaries and external service contracts.
2. Continue `func_80031FBC` environment/collision paths and recover additional complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
