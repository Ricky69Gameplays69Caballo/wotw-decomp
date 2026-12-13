# Whole-game checkpoint 273 — Kitchen idle-to-countdown transition

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added readable C++ `ProcessKitchenIdleCountdownTransitionPath` for the Kitchen state-0 path beginning at DOL `0x8006F314`. The path checks the event deadline and global gate, advances to state 1 with a 120-tick countdown, optionally adds a camera control point when the camera flag is `0xC7`, then starts the Kitchen level sound and music event.

The pristine-DOL differential passes **525 cases**. It covers unsigned deadline boundaries and wraparound, the global gate, flag values around `0xC7`, and randomized inputs. Calls to `TIME_GetElapsedGameTime`, `AddControlPoint`, `StartLevelSound`, and the music helper are intercepted consistently; their arguments, return value where applicable, and ordering are compared. Event memory and the uninitialized sound-position scratch bytes are compared. This is path-level recovery only; it does not verify the complete `Process__10CKitchenSE` routine or its whole-function ABI.

Added the source to the original-source build and to the Kitchen path inventory with zero routine/byte coverage credit. Build succeeds with **220 source modules**. Refreshed the hash-dependent Kitchen render differential: **1,536 cases pass**. Inventory and 13-input reconciliation pass.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The original-source build remains relocatable and nonmatching; no game boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-idle-countdown-transition-verification.json` (SHA-256 `E9BD0C12B013F2978C46276900E114FCE92DFF52FAA7AC9355CD4186A0649610`)
- Candidate: `research/kitchen_idle_countdown_transition.cpp`
- Linker: `research/kitchen_idle_countdown_transition.ld`
- Verifier: `tools/verify_kitchen_idle_countdown_transition.py`
- Build object bundle SHA-256: `B92D7A7CC155FB387D3148E34F2C41F1B424B80E38A35CF81BB1F5E5E42B49C4`
- Build manifest SHA-256: `9DAE2C3C3C09B9CF32A4CC358FC602BB1E2211075D70111ACF2FDCC821B34D8C`
- Prior Kitchen idle geometry path (`0x8006F1C4–0x8006F260`) remains verified in **448 cases**; inventory lists both paths separately.

## Next work

Recover and verify further branches of `Process__10CKitchenSE`, then compose the recovered pieces in a full-entry candidate with explicit dependency coverage. Continue broad recovery across player/combat, battle, engine/bootstrap, frontend/audio, SDK/runtime, and binary/data layout. Keep path-only results separate from full-routine and byte-coverage claims.
