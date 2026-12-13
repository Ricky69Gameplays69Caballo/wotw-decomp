# Whole-game decompilation checkpoint — callback-list dispatcher

## Recovery increment

Reconstructed complete 128-byte `func_800C82DC` in `research/frontend_misc_candidates.cpp` and connected `func_800C7CD0` to the source implementation. The dispatcher walks linked record batches, checks each record's signed status, invokes the supplied callback for active entries, and ORs callback results.

The direct dispatcher verifier passes 64 DOL cases across one to three linked batches, empty and signed-negative counts, mixed positive/negative active statuses, callback order/arguments, and result aggregation. The stream path passes 96 DOL cases, including its null-stream error path dispatching through active nested stream records. The combined frontend verifier passes 2,498 cases across twenty-seven routines. Shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory, and 13-input reconciliation pass. Inventory reports 1,391/2,381 routines and 274,416/771,668 game-specific bytes (32.9157%); 635 assembly fallbacks/485,704 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `9eef3dd7d162293458a2b6b30832968d729640084d42300f3704a72387fb2397`
- `tools/verify_frontend_misc_init.py` — SHA-256 `c936a85887969e0ed97a29cff8388ee03fc1d5476e546e933eb3dc32feca6ab7`
- `tools/build_full_game_inventory.py` — SHA-256 `30bad37ac9f597e41c00aa80736709b1f58c0171d2c6152d9bb4b384944919f4`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `6f8b0fc736a54bf198d6a595d3575447ba679f017bcc29e1d069b1af521b55c6`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `3fe4ab8b922706be086bf9591e58eb1a5a4e061fd5961a0fe9f96eb5f31fcf4e`
- `build/original-build/original_recovered_all.o` — SHA-256 `0e735237c77efea403f576dc20240af2c2c1d74959c1bf5160197d466c1cfff7`
- `build/original-build/original_build_manifest.json` — SHA-256 `760e1d4b5072acf6364fa5b722bb0b68d94f26b007b33dc273aa792d179258d7`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `ee50da439a5fb10a59e3dda9c8265c7029ea1376422c7cdcaaa46a820444ebdb`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `08c8e091d40e7947edfcad93cf33425655793baec6f02278356366ac0a2798ca`

## Next

1. Continue the nearby frontend stream and file I/O routines, including `func_800C733C` and the small seek/close wrappers.
2. Return to `func_80031FBC` environment/collision work and recover additional complete game-owned routines.
3. Continue remaining fallbacks across collision, player/combat, arena logic, frontend, and audio/runtime; pursue executable matching separately.

Whole-game decompilation remains active and incomplete.
