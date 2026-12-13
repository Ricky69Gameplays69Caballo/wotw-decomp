# Whole-game checkpoint 282 — Kitchen idle geometry dispatch

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added `ProcessKitchenIdleGeometryDispatchPath`, composing the phase-1 randomized geometry setup and the non-phase-1 static ice/condensation position update through the DOL continuation at `0x8006F260`. The candidate performs the texture-reset call, selects two renderer records by resource name, and, for phase 1, applies three independent random offsets to each record's XYZ position.

`tools/verify_kitchen_idle_geometry_dispatch_path.py` passes **656 pristine-DOL comparisons**. Fixtures exhaust all 256 phase-byte values and add 400 randomized cases with varied geometry IDs and finite random offsets. Event and full geometry-table memory, reset/lookup/random helper arguments, return IDs, random values and call order are compared. Helpers are intercepted identically; their internals are outside this path claim.

The candidate is integrated into the original-source build, which succeeds with **228 modules**. Kitchen render verification was refreshed and passes **1,536 cases**. Inventory refresh and 13-input reconciliation pass.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. This is path-level evidence and receives no routine/byte credit; `Process__10CKitchenSE` remains assembly-backed outside its verified paths. The original-source build remains relocatable/nonmatching; no game boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-idle-geometry-dispatch-path-verification.json` (SHA-256 `34DD7F70430AD6AC0DFB050B5A9EDF9E9BEEAA9C8A7C69BFF431D5D58D095D20`)
- Candidate: `research/kitchen_idle_geometry_dispatch_path.cpp`
- Linker: `research/kitchen_idle_geometry_dispatch_path.ld`
- Verifier: `tools/verify_kitchen_idle_geometry_dispatch_path.py`
- Build object bundle SHA-256: `4CB210C6D6116AE5EFC09F49C359ABC05D315BF0822B6A5874F09142C99E269D`
- Build manifest SHA-256: `AA37DE2F54E55EA9183D637133AEB0856E803327DCEAC5CCE3039EC78C05233A`

## Next work

Continue composing the remaining Kitchen state-dispatch, freeze/unfreeze and event-creation branches toward a full-entry candidate. Keep broadening whole-game recovery across player/combat, battle lifecycle, engine/bootstrap, frontend/audio, SDK/runtime and DOL/data layout.
