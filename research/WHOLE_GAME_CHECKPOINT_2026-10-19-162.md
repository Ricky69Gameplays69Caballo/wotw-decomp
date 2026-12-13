# Whole-game decompilation checkpoint — frontend stream read path

## Recovery increment

Reconstructed complete 244-byte `func_800C7CD0` in `research/frontend_misc_candidates.cpp`. It supplies a default context, lazily initializes the stream bundle when needed, updates stream positions and requested length, loops over the indirect read callback until the pending range is consumed, and sets the error flag when a callback returns a nonpositive count. The null-stream path reports through `func_800C82DC` and preserves that reporter's return value.

Ninety-six DOL comparisons exercise null reporting, default context selection, lazy initialization, disabled and empty ranges, chunked reads, callback errors, and random stream fields. The verifier compares callback arguments/order, stream state, lazy context and descriptor memory, stack, and preserved registers. Combined frontend verification passes 2,434 cases across twenty-six routines. Shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory, and 13-input reconciliation pass. Inventory reports 1,390/2,381 routines and 274,288/771,668 game-specific bytes (32.8991%); 636 assembly fallbacks/485,832 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `91381a425f5a0ea2b1b844e52cfae0a647f3585f673265ba1f52493d08cada3c`
- `tools/verify_frontend_misc_init.py` — SHA-256 `3f1834d4ce9563dc8aa4f2232a207b085a43057201b80e3f5c5e4dee4ef1e6cb`
- `tools/build_full_game_inventory.py` — SHA-256 `5085068ba629d3c4fdd323ed3c34fef108e34fd8fdbe79f7f9e5e869ee4e3eab`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `a0a125f2ef217826352dd32da94cba8aee8c68caddc8fed6b4b58014d19f95ef`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `b6b4b2f6ef1492b3a3ee37f2237fa801528f98faf1f9b179dfe9c52ce4a9b1fd`
- `build/original-build/original_recovered_all.o` — SHA-256 `8fafb9ff3198a410d9127e99765d58e64fc0c085c1b87af4427b2cbf931b0672`
- `build/original-build/original_build_manifest.json` — SHA-256 `467922da72c6b52d0e22636c34fbfba5fd82453e14fdb46dd595a2b14148d038`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `5e2ec4a0a1a6cd689a08c20b28f85076285986f806d2e6928a3ead0d8a0b5084`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `2563c355243ceb5f454cee79a4022a89f6127e3eb46f24cfe5f1652d2df45862`

## Next

1. Recover `func_800C82DC` callback-list dispatch to remove the stream error-report path's assembly dependency.
2. Continue nearby frontend stream I/O routines, then return to `func_80031FBC` environment/collision paths.
3. Recover remaining game-owned routines across collision, player/combat, arena logic, frontend, and audio/runtime; pursue executable matching separately.

Whole-game decompilation remains active and incomplete.
