# Whole-game decompilation checkpoint — frontend vector normalizer

## Recovery increment

Reconstructed complete 184-byte `func_800C0EE4` in `research/frontend_misc_candidates.cpp`. It computes squared vector length with the original fused multiply-add order, calls the DOL's `sqrt` routine at `0x800810E4`, leaves zero-length vectors unchanged, and scales nonzero vectors by the reciprocal length. The recovered `func_800C01D0` now calls this readable implementation in the candidate build; the original DOL path still uses the original normalizer.

The combined frontend verifier passes 1,410 cases across seventeen routines. This normalizer's 128 cases cover zero, axis-aligned, negative, small-magnitude, infinite, NaN and randomized vectors. Input and output bytes, guard bytes, stack, and preserved registers compare against pristine DOL execution. Shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory and 13-input reconciliation pass. Inventory reports 1,381/2,381 routines and 272,416/771,668 game-specific bytes (32.6565%); 645 assembly fallbacks/487,704 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `98e7924e435b02068ec49f2736b14128e2070a59e27a531baa8bc03da4ab113a`
- `tools/verify_frontend_misc_init.py` — SHA-256 `57142785dcd96d07b03460649b655d432d3cf5cb0356323dba4184b220534ba9`
- `tools/build_full_game_inventory.py` — SHA-256 `740aed5fb0ac71b5782379769020bc5e63cb560d54afc2029d88f55cce360d3b`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `1a38ba8aa453317c009278250ea8e78f5640af656e457d825de7ef8305eeda3e`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `82bed28f70c8b5cb74ea030d31d5e7b9d5cb53f5f71d88194e37acbc830a763b`
- `build/original-build/original_recovered_all.o` — SHA-256 `2ea8c2f715ce4ac9ea3159bbd9b9eeb22c891eefbc35d6c07df5c5a69ba30973`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `5d0324881b267432914399ab3df721b8a9e947fb0bb5ca0caf0214f923b399c7`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `3b0f63ae7e45dfa0328a857cc27d1717aaec4c3aba9788d25be1633c29ebcad1`

## Next

1. Continue nearby frontend math and lifecycle helpers, updating caller implementations to use recovered dependencies where appropriate.
2. Continue `func_80031FBC` environment/collision paths and recover additional complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
