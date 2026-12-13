# Whole-game decompilation checkpoint — APP_Process state-4 dispatch

## Recovery increment

Recovered the missing state-4 transition dispatch in `research/app_process_candidates.cpp`, covering DOL `0x8000DDF4–0x8000DE54`. After the common per-frame preamble, a zero transition byte advances the application state to 5 and frontend stage/substage to `0/14`; a nonzero byte advances to state 2 and stage/substage `0/6`. `tools/verify_app_process_state4_dispatch.py` passes 512 pristine-DOL comparisons: every byte value 0–255, plus 256 deterministic repeats, crossed with both clear/set frame-mask values. It compares service order and arguments, game/global/frontend memory, state/stage outputs, and stack boundary. Preamble dependencies are return-only hooks; their implementations are outside this slice's claim.

All 27 APP_Process path verifiers were rerun after the shared source change; all pass at the current source hash and total 4,078 comparisons. The state-4 path is still path-level evidence: `APP_Process__Fv` remains an assembly fallback, with no function/byte credit.

## Build and inventory

The original-source relocatable build succeeded with 120 object artifacts, and its manifest hashes the updated `research/app_process_candidates.cpp`. Inventory generation and 13-input reconciliation pass. Whole-function coverage remains 2,381 routines, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime functions (172,972 bytes). The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed files

Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). New report: `build/research/app-process-state4-dispatch-verification.json`; verifier: `tools/verify_app_process_state4_dispatch.py`; candidate source SHA-256: `0748b0b76f9f65d18c5db0fff917e0b18e8956667f1f54c4721198415fc9d328`. Added its path-only row in `tools/build_full_game_inventory.py`, rebuilt `build/original-build/`, regenerated `research/FULL_GAME_PROGRESS.*` and reconciled progress; refreshed `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Recover state 4's full stage-dependent body after the initial dispatch, particularly stages 0–13 and their transitions into state 2 or 5, preserving called-service boundaries and verification scope.
2. Join `APP_Process` dispatch, state paths, stage handling and shared epilogue only as evidence permits; retain assembly fallback until the entire 6,204-byte routine is reconstructed and verified.
3. Continue whole-game work outside the lifecycle function across movement/collision callers, player/combat, arena events, frontend, audio/runtime, and executable data/layout. Both readable-source and binary-matching objectives remain incomplete.
