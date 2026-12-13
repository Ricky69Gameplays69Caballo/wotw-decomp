# Whole-game checkpoint 272 — Kitchen idle geometry branch

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added readable C++ `ProcessKitchenIdleGeometryPath` for the Kitchen event's non-transitioning geometry branch at DOL `0x8006F1C4–0x8006F260`. It performs the two `PSR_ReturnGeometryFromID` lookups (ice and condensation resources) and copies the event XYZ coordinates into the matching renderer records. The path candidate is compiled into the original-source relocatable bundle.

`tools/verify_kitchen_idle_geometry_path.py` passes **448 pristine-DOL comparisons**. Fixtures exhaust all 256 possible return IDs for the first geometry, pair each with a varied second ID, and add 192 randomized lookup/coordinate cases. The verifier compares both full geometry tables, the event bytes, both helper call arguments/resource names/order/returns, and FPR state. The lookup helper is intercepted identically. GPRs are excluded because the DOL comparison enters and exits at a mid-function boundary while the candidate is a standalone C function. This is path-level recovery only: it does not verify the rest of `Process__10CKitchenSE` or claim whole-function/byte coverage.

The inventory lists the path as verified with zero routine and byte coverage credit. The original-source build passed with **219 modules**, aggregate relocatable object SHA-256 `B23296951FDB6F5E2EAA50AD5AE9A8140DF457AFD2944233CEF37A29C09E24B0`, and manifest SHA-256 `9C7A08010D7A6EC72EF7E55E8362F26E5FBF848E1AC4281763C3E9594329503C`. Kitchen render verification was refreshed after the build/inventory script edits and passed **1,536 cases**. Inventory refresh and 13-input reconciliation passed.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The build is relocatable and nonmatching; no game boot/play validation was performed.

## Evidence

- Path report: `build/research/kitchen-idle-geometry-path-verification.json` (report SHA-256 `D7DF80ED3FD0FE6D35A6BAAB295D983321D63EEF4EDF58809D09E54654070402`)
- Candidate: `research/kitchen_idle_geometry_path.cpp`
- Linker: `research/kitchen_idle_geometry_path.ld`
- Verifier: `tools/verify_kitchen_idle_geometry_path.py`
- Original-source build manifest: `build/original-build/original_build_manifest.json`
- Live inventory: `research/FULL_GAME_PROGRESS.md`

## Next work

Continue recovering the uncovered `Process__10CKitchenSE` branches and verify a full-entry candidate. Also use the newly composed renderer cursor chain in Kitchen's water-mesh caller. Broaden implementation across player/combat, battle, engine/bootstrap, frontend/audio, SDK/runtime, and DOL/data-layout. Maintain separate claims for readable source behavior, exact instruction matching, and full-DOL matching.
