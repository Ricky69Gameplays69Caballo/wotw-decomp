# Whole-game decompilation checkpoint — APP_Process frontend stages 12–13

## Recovery increment

Recovered state-5 frontend stage 12 and stage 13 in readable C++ at `0x8000E868–0x8000EAA8`. Stage 12 initializes the selected audio object's music with mode 0, then advances the frontend stage from 12 to 13. Stage 13 applies the widescreen setting, enables black-as-alpha, starts the fade, initializes the camera, selects arena-specific level sound cues, sets application state 6, and advances the frontend stage from 13 to 14.

`tools/verify_app_process_state5_stages12_13.py` passes 514 full-entry pristine-DOL path comparisons through the shared tail. It checks stage 12 under both frame-mask conditions and exhausts all 256 arena IDs for stage 13 under two widescreen/frame-mask combinations. Service order and arguments, arena sound IDs, application/frontend/game memory, state transitions and stack boundary are checked. The temporary sound-buffer address is normalized because the candidate and original use different stack-frame offsets; audio object, sound ID and ordering remain compared. External audio, graphics and camera service bodies are hooked, so their internal effects remain outside the path claim.

All 28 APP_Process path reports now pass against the same candidate-source hash, totaling 4,592 cases. State 5 stages 0–13 have individually checked path implementations, but the enclosing `APP_Process__Fv` is not reconstructed or generally verified; it remains assembly-backed and gets no function/byte credit.

## Build and inventory

The original-source relocatable build succeeds with 120 object artifacts and includes the current `research/app_process_candidates.cpp` hash. Inventory generation and 13-input reconciliation pass. Whole-function coverage remains 2,381 routines, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). Assembly fallbacks: 661 routines / 489,668 bytes. SDK/runtime: 355 / 172,972 bytes. This is not a matching DOL and has not been boot/play validated. Target DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). Candidate source SHA-256: `5575fc1fe234a226b8d954b176d79692efde198e5f81f93eb776c73624aa7a48`. Added `tools/verify_app_process_state5_stages12_13.py` and `build/research/app-process-state5-stages12-13-verification.json`; added the path-only inventory row; reran all 28 APP_Process path verifiers; rebuilt the original-source bundle; refreshed full/reconciled inventory and `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Resume across subsystems at `func_80031FBC` (`0x80031FBC`, 5,548 bytes), a major environment/terrain collision fallback. Map its callers, data dependencies and branch structure before choosing a bounded C++ reconstruction target.
2. Preserve and extend collision/movement differential evidence using actual callers and environment fixtures; distinguish path coverage from whole-function coverage.
3. Continue across player/combat, arena events, frontend, audio/runtime and executable data/layout. Both readable-source recovery and matching-DOL work remain incomplete.
