# Whole-game checkpoint 283 — Composed Kitchen phase dispatch

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added `ProcessKitchenStateDispatchPath`, composing the geometry reset/position setup, active-player unfreeze scan and phase 0–4 dispatch from DOL `0x8006F09C` through the shared exit at `0x8006F674`. It routes phase 0 into the idle deadline transition, phase 1 into countdown expiry, phase 2 through freeze-scale/camera dispatch, phase 3 into randomized deadline rearm, and phase 4 into timer expiry.

`tools/verify_kitchen_process_state_dispatch_path.py` passes **2,048 pristine-DOL comparisons**: all 256 phase-byte values crossed with seven countdown values, plus 256 randomized fixtures. Event/effect/renderer tables, camera/audio/global state, helper arguments and ordered calls are compared. Engine, renderer lookup, RNG, camera, audio, effect and unfreeze helpers are intercepted identically. Stack-local scratch contents are excluded because the C candidate and DOL routine use different frame layouts.

The candidate is integrated into the original-source build, which succeeds with **229 modules**. Kitchen render verification was refreshed and passes **1,536 cases**. Inventory refresh and 13-input reconciliation pass.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. This is composed path-level evidence with no routine/byte credit. It begins at `0x8006F09C`; the earlier water/geometry loop remains outside scope, so full `Process__10CKitchenSE` is not yet reconstructed. The original-source build remains relocatable/nonmatching; no game boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-process-state-dispatch-path-verification.json` (SHA-256 `BBA2C5B1BD7B5B7EC11DB48952891793A4B1E9C320EEE9DD7084EB453C91B2C9`)
- Candidate: `research/kitchen_process_state_dispatch_path.cpp`
- Linker: `research/kitchen_process_state_dispatch_path.ld`
- Verifier: `tools/verify_kitchen_process_state_dispatch_path.py`
- Build object bundle SHA-256: `CE5A5C932B9DBA21128F13509B0DE46096C308D4B3B2A1FAB2A78B20B7B08A66`
- Build manifest SHA-256: `39A46656B6C280AF5C33F89DEE188A83878B1CC7275F0FC2CCA3596DC037D791`

## Next work

Compose the earlier water-animation, mesh traversal, geometry-counter/effect and periodic-effect branches with this state-dispatch path, then verify the broadest reachable `Process__10CKitchenSE` entry. Continue the whole-game backlog across player/combat, battle, engine/bootstrap, frontend/audio, SDK/runtime and DOL/data layout.
