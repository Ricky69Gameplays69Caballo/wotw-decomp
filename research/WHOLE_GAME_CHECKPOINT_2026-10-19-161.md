# Whole-game decompilation checkpoint — frontend stream initialization

## Recovery increment

Reconstructed and verified two adjacent frontend routines in `research/frontend_misc_candidates.cpp`:

- `func_800C7DC4` (92 bytes) initializes an embedded stream object, writes caller flags/type/context, clears runtime fields, installs four fixed callback pointers, and stores the object's self pointer.
- `func_800C7E20` (176 bytes) constructs the stream bundle, initializes three embedded stream objects through the recovered `func_800C7DC4`, and publishes the shared descriptor pointer and fields.

Each routine passes 64 randomized full-memory comparisons against DOL execution. The constructor check includes the whole object, shared descriptor memory, stack, and preserved registers. Combined frontend verification passes 2,338 cases across twenty-five routines. Shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory, and 13-input reconciliation pass. Inventory reports 1,389/2,381 routines and 274,044/771,668 game-specific bytes (32.8675%); 637 assembly fallbacks/486,076 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `1777b4c2926490ed2536ead98b34c06617abf59700b647b906745dd08f3900a6`
- `tools/verify_frontend_misc_init.py` — SHA-256 `4bb8e5b1f8ed655de4e8618ba8ec1490c394de1e8cccc34723eb3928afc53c71`
- `tools/build_full_game_inventory.py` — SHA-256 `db1d031aad54d5fc765dbd5e105e3be5cb6421e629472b471a9757325ba9e224`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `461d7b5b14285a58005891be5d72efd5fde91b2e1b4c7505e02508e42db133a1`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `3720c84b6c23fa21c87e03dfe5eb8928839f9ae7396c2c98db993ba8deafdacf`
- `build/original-build/original_recovered_all.o` — SHA-256 `446b4f99a2a12ce03b50f5dfddbe88006dc2b26dd5aa88cb3c500e13ca43e8a8`
- `build/original-build/original_build_manifest.json` — SHA-256 `c07e2a3b7a7c6d698810b66215e9f89f05839c3d5166e817ef6a929d1a1c42af`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `2eeb0dd9d1b4daa1be104a03d82f2c3655313e2543e1ad9915e1489a5e35d41a`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `9681036ea378744121a4f17b3bc2811db7e42ca187f15b428e5b377ac5a38932`

## Next

1. Continue nearby frontend stream I/O and resource routines, including the `func_800C7CD0` processing path.
2. Return to `func_80031FBC` environment/collision work and recover more complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend, and audio/runtime; pursue executable matching separately.

Whole-game decompilation remains active and incomplete.
