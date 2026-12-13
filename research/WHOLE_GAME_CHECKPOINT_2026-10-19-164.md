# Whole-game decompilation checkpoint — aligned file read

## Recovery increment

Reconstructed complete 264-byte `func_800C733C` in `research/frontend_misc_candidates.cpp`. It aligns file positions down to four bytes, clips the requested range to the file size, reads through the original 128 KiB staging buffer in chunks, copies into the caller's buffer, and advances the object's position by the bytes copied. Low-level transfer (`func_800C7298`) and copy (`0x800827D0`) remain isolated DOL service boundaries.

The 96 DOL comparisons cover all four position alignments, zero and short reads, exact and adjacent 128 KiB boundaries, multi-chunk transfers, file-size clipping, staging read sizes/offsets, copy spans, destination bytes, updated file position, and preserved registers. Combined frontend verification passes 2,594 cases across twenty-eight routines. Shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory, and 13-input reconciliation pass. Inventory reports 1,392/2,381 routines and 274,680/771,668 game-specific bytes (32.9499%); 634 assembly fallbacks/485,440 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `41a3c22fe8f1b8af52d64b6661126853c52a3c6e36dca9af5e5f28e076909d7d`
- `tools/verify_frontend_misc_init.py` — SHA-256 `dfbe370f3d5d178a12c56c0f68afa86bf4d06e5871d60205986632b31d1fe86f`
- `tools/build_full_game_inventory.py` — SHA-256 `d1b67db5a0b076646713dc9670a10e0d301c11ce20a2695c63f83c9a713a7cb4`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `6da9eb3eb8e666d738a2e689f24c79f93c33332d8eb46457c202b8676dab6534`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `e3afddaf12abecb0da060fca4ee94084fcb735e65bc547f3afef5748ee381a13`
- `build/original-build/original_recovered_all.o` — SHA-256 `f8acfd94295ea8414f9a4ef14b0e90809f2f2cada71b3bd294af5ee8c81db574`
- `build/original-build/original_build_manifest.json` — SHA-256 `c186f7212aa1e19493a29153cb4d512ecd1deb9b3de13eaef149aeb7d0370c3a`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `945c9af968dd17eff5e1430d7429b8e696c94af14a7a1d29ca6807f298e84711`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `56143eea017a7615cd8804cd1acafcdd53b439c9f7496934bfa738e643648d7b`

## Next

1. Recover `func_800C7298`, the lower-level asynchronous transfer and completion loop behind the aligned file reader.
2. Continue neighboring frontend file and resource routines.
3. Return to `func_80031FBC` environment/collision paths and continue across other game-owned assembly fallbacks; pursue executable matching separately.

Whole-game decompilation remains active and incomplete.
