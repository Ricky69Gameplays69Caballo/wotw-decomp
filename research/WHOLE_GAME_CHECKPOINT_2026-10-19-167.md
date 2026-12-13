# Whole-game decompilation checkpoint 167 — 2026-10-19

## Recovery increment

Added `research/environment_state4_path.cpp`, a readable reconstruction of the state-4 timer branch inside the 50-entry `func_80031FBC` CEnvironment processing loop: increment the 32-bit timer, compare it unsigned to the global interval, and advance the object to state 3 when the timer exceeds the interval. The candidate also reproduces the per-entry auxiliary-field clear. Its full original-DOL loop differential verifier passes 2,676 cases across all 50 slots, interval/timer boundary and wrap cases, random cases, and multi-object cases; it compares the entire 0x60000-byte environment fixture, callee-saved GPRs/FPRs, and stack.

All 13 inventoried CEnvironment path segments are currently hash-bound and verified, including the 12 prior paths refreshed against current sources. The path segments are explicitly partial: they receive no routine-count or byte-coverage credit and do not constitute a complete `func_80031FBC` reconstruction. Original-source relocatable build succeeds. Whole-game inventory remains 1,396/2,381 verified routines and 275,080/771,668 game-specific bytes (33.0018%); 630 assembly fallbacks/485,040 B and 355 SDK/runtime functions/172,972 B. Reconciliation checks 13 inputs.

The output remains a relocatable source object, not a matching DOL. No boot/play validation was run. Target DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state4_path.cpp` — `8e492cc69a0163002de9a46d7cf77f44ac657cf5f6eac8c510d2a0fde20caeae`
- `research/environment_state4_path.ld` — `acdee8a7bcee06a9625df9a8a0ae0cdbc0095112fff5778559ee1a489bd7d8a0`
- `tools/verify_environment_state4_interval_path.py` — `fce86883daade964ec200dcaa8e1bb3c5fb2d44ad1c7cd26616ebd7a1b645151`
- `research/environment_process_paths.cpp` — `a1f496e8cbeeb76d4cbf644b214d7c28e33b80fa3b5d8ef20fc2b135f7ead841`
- `tools/build_original.py` — `92824fac38b5f2a13d82b4772e8e46381b703f69217ea814e20e1c60b7076010`
- `tools/build_full_game_inventory.py` — `66e7f2e236673ff61d123eb3d0b342bd7cbc649f6ac55fbebc1241b40fdf0945`
- `build/research/environment-state4-interval-path-verification.json` — `913872b767d46b537be71dcf0e5cdceb1423058076c4fcfbc92ddcfadfd990d6`
- `build/research/environment-process-paths-verification.json` — `9fdfbd62163cbf9a6455060d4e5ed32dc8f16a5cd7aecbcf3b0136983e8397bb`
- `build/research/environment-state2-counter-path-verification.json` — `1b8a5fdc6a770c74c248c8e8fab8e736d60333391c3608b107247ff85c97aedd`
- `build/research/environment-state2-threshold20-path-verification.json` — `14d7cdd53e41d5a2bc51e53846ac174a6afb9028dc5de3783752cbd3d5bc7694`
- `build/research/environment-state2-threshold70-path-verification.json` — `664dc67222b99b9a34762cb68da557f6b78ab741bee03bc52e83fbdef75a923d`
- `build/research/environment-state2-threshold70-all-arenas-verification.json` — `687c09331e686bec9dee39c329a29b385198411640b541ef7098761e07a04e13`
- `build/research/environment-state3-timed-transition-path-verification.json` — `773bac95cfdc5c242eab97249f2eda2d7af627dbba7deace5f6cd03e8230ae3d`
- `build/research/environment-state3-bomb-case-path-verification.json` — `7ba4db431c63aa959a14ed5efc0aa76b711835bcaef6199ba9b80ef7abc02dec`
- `build/research/environment-state3-subtype2-empty-list-verification.json` — `9af457bd94cbe41d2648d38e843af3bd9d0452f30557f54a8e1812dda7d7ed51`
- `build/research/environment-state3-subtype2-selection-verification.json` — `df8d02d570935f1d45d632a91411cc0f75f3b39c3745606a79254e29ef431989`
- `build/research/environment-state3-subtype2-dispatch-verification.json` — `ff2ed55a89417040717ba2fedba5e06fe0cedb86cdbc2ed9b9a6b13cd64b36da`
- `build/research/environment-state3-subtype2-no-selection-verification.json` — `f140ab69ed42b9c36e6413552b6e704b40838cd26c53424272eb4554caa362db`
- `build/original-build/original_recovered_all.o` — `03e23b681a22625f3a4f5a15ece8972cc5111a2d162db73bb04c30579156ac60`
- `build/original-build/original_build_manifest.json` — `3d9ee4d0eb388a4f6de670da46e46fd7c64c7368dac40d950ac95a077768c8e5`
- `research/FULL_GAME_PROGRESS.json` — `d05bedbb5ec09adb9d7610381a25b77d60458da620eb287df7a4030dff219da3`
- `research/MERGED_DECOMP_PROGRESS.md` — `b4cc4433b3f7d14275103f045add9688512e13ecc495858b5f025fdb48abc022`

## Changed paths relative to preserved baseline

- `research/environment_state4_path.cpp`, `research/environment_state4_path.ld`
- `tools/verify_environment_state4_interval_path.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state4-interval-path-verification.json` and refreshed `func_80031FBC` path-segment reports
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue the remaining state branches in `func_80031FBC` with caller-grounded path segments, then move across the remaining game-owned engine/player/combat/frontend/audio fallbacks and pursue the full matching-build axis independently.

Whole-game decompilation remains active and incomplete.
