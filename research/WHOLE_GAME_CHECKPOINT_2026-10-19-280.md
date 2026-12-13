# Whole-game checkpoint 280 — Composed Kitchen freeze dispatch

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added `ProcessKitchenFreezeDispatchPath`, which composes the previously verified freeze-scale counter path with both continuations in the DOL: phase 52 proceeds through the player/effect scan, FPS delay selection and optional camera-point removal; phase 26 sets the effect-system gate. The composed C++ entry covers `0x8006F450–0x8006F674` for this phase-dispatch flow.

`tools/verify_kitchen_freeze_dispatch_path.py` passes **1,280 pristine-DOL comparisons**, exhausting every counter byte with varied FPS values, player/effect records, camera identifiers and prior effect-gate values. It compares event/effect memory, player state, camera-removal arguments, and final continuation. The camera helper is intercepted identically. This remains path-level evidence and receives no routine/byte credit; other Process branches remain outside its scope.

The candidate is integrated into the original-source build, which succeeds with **226 modules**. The hash-dependent Kitchen render verifier was refreshed and passes **1,536 cases**. Inventory refresh and 13-input reconciliation pass.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `Process__10CKitchenSE` remains assembly-backed apart from its separately recorded paths. The original-source build remains relocatable/nonmatching; no game boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-freeze-dispatch-path-verification.json` (SHA-256 `E5D47F25CA6042305F838B6721D090C6323FA16F25F07C03EE87C98BBAE60394`)
- Candidate: `research/kitchen_freeze_dispatch_path.cpp`
- Linker: `research/kitchen_freeze_dispatch_path.ld`
- Verifier: `tools/verify_kitchen_freeze_dispatch_path.py`
- Build object bundle SHA-256: `250873FC123F916123CC5FF6464273D5DB6F0DF8A9A33E030BC874812CAAC13C`
- Build manifest SHA-256: `2286C46A0631692555729D7F9CCDDC8119D087F7129248DEDDE58CF98CA81A6C`

## Next work

Recover the remaining `Process__10CKitchenSE` phase dispatch and effect/geometry branches, then expand composition toward a full-entry candidate with explicit dependency coverage. Continue whole-game recovery across player/combat, battle, engine/bootstrap, frontend/audio, SDK/runtime, and DOL/data layout.
