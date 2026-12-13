# Whole-game decompilation checkpoint — state-3 subtype-2 player selection

## Recovery increment

Added `Func80031FBCState3Subtype2SelectPlayerPath` to `research/environment_process_paths.cpp`, reconstructing the state-3/subtype-2 scan prefix in `func_80031FBC` through join `0x80032498`. It filters player rows whose pointer pair is incomplete, computes distance from the environment object, adds the owner-stat adjustment to the character radius table entry, and returns the first qualifying player record. Differential evidence revealed that the original stops at the first match; the C++ candidate now does the same.

The verifier passes 812 pristine-DOL cases with 1–4 player records, skipped rows, all-near/all-far and alternating match patterns, first-match selection with multiple qualifying records, and single-precision threshold neighbors. It compares the candidate return pointer with original `r27` captured at `0x80032498`, and checks that original/candidate call the same number of magnitude helpers. `MATHS_VectorMagnitude__FP5Vec3F` at `0x800037C0` is called from the original DOL and is separately reconstructed/verified. Pickup, mine and object-destruction callbacks after the join are not included.

All nine `func_80031FBC` path verifiers are current and pass 10,623 combined cases. Other object states, state-3 subtype callbacks and nonempty-list behaviors outside the selection prefix remain incomplete; the 5,548-byte parent routine remains assembly-backed. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Build and inventory

The original-source relocatable bundle builds with 120 modules and 121 artifacts; `original_recovered_all.o` SHA-256 is `ed49043a1470044276a77a99241408101ad72795cf28f0e793f867028f8bfc2c`. It is not a matching DOL. The inventory lists nine path-only entries with zero function/byte credit. Whole-function coverage remains 1,365/2,381 routines and 270,452/771,668 game-specific bytes (32.4020%), with 661 assembly fallbacks/489,668 bytes and 355 SDK/runtime routines/172,972 bytes. Inventory generation and 13-input reconciliation pass; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/environment_process_paths.cpp` — SHA-256 `823dbe2af4fc34371dcbe7ba497c8a00d9dce79f117ce6569753b924d99aa604`
- `research/environment_process_paths.ld` — SHA-256 `f0409223e37a3b1a5df0a7690ce86ff18dd57c6791d00cb94c6f440f3e9b697e`
- `tools/verify_environment_state3_subtype2_selection.py` — SHA-256 `64bf62071d717d9c10a1d63e5b5a393753112388f6e781958689e46a9a8bb29c`
- Eight supporting environment path verifiers under `tools/`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- Nine passing reports under `build/research/`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next

1. Recover post-selection subtype 5/6/8 branches at `0x800324A0–0x80032568`: powerup pickup, mine behavior, sound, random choice and object destruction. Keep callbacks external only at verified service boundaries.
2. Continue state-3 subtype 2 cases with multiple valid but out-of-range players and refine actual player/arena fixtures.
3. Continue remaining states in `func_80031FBC` and broaden the full-game backlog across collision/movement callers, player/combat, lifecycle, arenas, frontend, audio/runtime and executable layout/matching.

The whole-game decompilation remains active and incomplete.
