# Whole-game decompilation checkpoint — frontend shutdown sequence

## Recovery increment

Reconstructed complete 104-byte `func_800C0300` in `research/frontend_misc_candidates.cpp`. It logs the shutdown request and calls `func_800C0C90` unconditionally. If the active flag at `0x80259730` is nonzero, it logs the active shutdown, clears the flag, then calls `func_800C015C`, `func_800C10AC`, `func_800CFD58`, `func_800CDC58`, and `func_800CA08C` in DOL order. The service bodies are intercepted at entry and remain outside this routine's claim.

The combined frontend verifier passes 1,218 cases across fifteen routines. This routine's 32 cases cover zero, nonzero, high-bit and randomized flags; they compare log order, service order, flag state, stack, and preserved GPR/FPR state with pristine DOL execution. The shared cleanup verifier passes 8 cases.

Original-source relocatable build, inventory and 13-input reconciliation pass. Inventory reports 1,379/2,381 routines and 272,036/771,668 game-specific bytes (32.6073%); 647 assembly fallbacks/488,084 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `b2784019c0ff0fe27576b4daca47b97a94074f6e00a9866f5fc02a90caf9a2d1`
- `tools/verify_frontend_misc_init.py` — SHA-256 `e5bdc68a7c3404f64d42c554fbfa2a8bc52d4f6112c374c70fbeaebdc0d465da`
- `tools/build_full_game_inventory.py` — SHA-256 `9299bfe6b3504efe742214abc2fb1a23aa4ddc6d3f08d9eb48f5fb8f4794ae56`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `06232bfc9d92eb4318d8e3697e0f511ea4ec5190f1d8029438e08668766125d2`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `4e265e16d5ad04839bddd6e99e5307cb223a5d282b55b2d72e74d59bcee32231`
- `build/original-build/original_recovered_all.o` — SHA-256 `5d4bddb2fe84cf0a5b2455cbbd8fec8cce6b0de6f0614bf7f9c9bf6d0247f4e1`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `08c578215282a2c3bc46feb2995478e11e1475695d64229938e1e2c75117eb5d`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `7616970f96aad5fbf0d239811ff0ded126f48f89eebba3af53d7a989345bb91f`

## Next

1. Continue adjacent frontend lifecycle and error paths, distinguishing complete local behavior from external service boundaries.
2. Continue `func_80031FBC` environment/collision paths and recover additional complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
