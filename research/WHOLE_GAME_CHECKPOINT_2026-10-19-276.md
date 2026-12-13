# Whole-game checkpoint 276 — Kitchen freeze phase-52 player/camera transition

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added readable C++ `ProcessKitchenFreezeCameraTransitionPath` for DOL `0x8006F4D0–0x8006F59C`. On freeze phase 52 it moves the Kitchen event to phase 4, scans active player entries and their corresponding effect records, sets a four- or eight-second FPS-scaled delay, and removes the temporary camera control point only when the scan says it is clear. When removed, the event camera flag is set to `0xC7`.

`tools/verify_kitchen_freeze_camera_transition_path.py` passes **477 pristine-DOL comparisons**. Fixtures cover player counts 0–8, empty/full/alternating active slots, effect-record presence/absence, FPS values, and randomized masks. The verifier compares event/effect/player memory, timer, route, and camera-removal arguments. Camera removal is intercepted identically. The path is not full-function verification.

During verification, corrected the FPS global fixture/linker address to `0x800FC960`; the assembly's adjusted high/low relocation displays as `lis 0x8010` plus signed low `0xC960`. Candidate and DOL now consume the same FPS data.

Added the source to the original-source build and inventory path list with zero function/byte coverage credit. Build passes with **223 modules**. Kitchen render suite was refreshed and passes **1,536 cases**; inventory refresh and 13-input reconciliation pass.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The original-source build remains relocatable/nonmatching; no boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-freeze-camera-transition-path-verification.json` (SHA-256 `11C6E735104B01DDC375E0E8518A1546132C65F53E181CE34DEA3C5437DF74E2`)
- Candidate: `research/kitchen_freeze_camera_transition_path.cpp`
- Linker: `research/kitchen_freeze_camera_transition_path.ld`
- Verifier: `tools/verify_kitchen_freeze_camera_transition_path.py`
- Build object bundle SHA-256: `E6D9DA842DB8D411AC15C3F40D8E5E6D8E19403E3890B5929D52608F12B6443C`
- Build manifest SHA-256: `DC72A92C3924760CB431F4A4496330CA1678599D65CC9E99A967D533312E9CE7`
- The adjacent freeze-scale interpolation path remains verified separately (1,280 cases); countdown expiry (1,324), idle-to-countdown (525), and idle geometry updates (448) are also path-level only.

## Next work

Recover the remaining phase-4, phase-3, timer, camera, and audio branches in `Process__10CKitchenSE` and compose these path candidates into broader full-entry coverage. Continue broad recovery across player/combat, battle, engine/bootstrap, frontend/audio, SDK/runtime, and DOL/data layout; keep path-level and whole-function claims separate.
