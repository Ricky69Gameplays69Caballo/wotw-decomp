# Whole-game decompilation checkpoint — frontend vector orientation

## Recovery increment

Reconstructed complete 108-byte `func_800C01D0` in `research/frontend_misc_candidates.cpp`. It copies the input vector into the frontend's temporary vector at `0x80204510`, invokes the original DOL helper `func_800C0EE4` to normalize it, then writes `(z, y, -x)` into the oriented output fields starting at `0x8020451C`. The normalizer remains assembly-backed and is executed unchanged in both comparison runs.

The combined frontend verifier passes 1,154 cases across thirteen routines. This wrapper's 96 cases include zero, axis-aligned and negative vectors, small magnitudes, and randomized finite vectors. The verifier compares the entire affected global state window, unchanged input bytes, stack and preserved registers against pristine DOL execution. Shared cleanup verification passes 8 cases.

Original-source relocatable build, inventory and 13-input reconciliation pass. Inventory reports 1,377/2,381 routines and 271,872/771,668 game-specific bytes (32.5860%); 649 assembly fallbacks/488,248 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `a2a579532d48fb25c17e23f3606846d1dc5ae517aefa0dbe9977173f0894c404`
- `tools/verify_frontend_misc_init.py` — SHA-256 `35b3daf7112a6e76b03f99a4cc0a5ba555efc87a1db8a10b2c2b760f816730af`
- `tools/build_full_game_inventory.py` — SHA-256 `3d46aa2be6999a664323758fc0ae067daf6373a07be85522c83995df6929055f`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `59b24b972dc8f7dda3ad4f124cc8527979bd2761b491f94c955308ffd6bb5a79`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `eefee2ff4078a587fa326e6f9024200d035c18618ab546c3eebdf2e268d37faa`
- `build/original-build/original_recovered_all.o` — SHA-256 `e4b6767a935deee8ed3e3f6956b84a7353f7ac89bf45df194d1ace9ea3996ca4`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `8b29745514e6365d7a8adf54b62d65068ae19f49f3f4f570e75862ccab49f488`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `ccd84fa975c5350a685d9cfbc8bcd4548bdba96150aa0c121e548ee867b9e188`

## Next

1. Continue nearby frontend math/setup helpers, preserving the boundary between recovered callers and assembly-backed dependencies.
2. Continue `func_80031FBC` environment/collision paths and recover additional complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
