# Whole-game checkpoint 281 — Composed Kitchen geometry and effect path

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added `ProcessKitchenGeometryEffectPath`, composing the existing geometry-counter path with the two periodic effect spawns. From DOL `0x8006EF3C` to the `0x8006F09C` continuation, the candidate covers the active-scene gate, geometry cursor traversal and row update, 60-tick counter wrap, and conditional 30-tick and 20-tick effects.

`tools/verify_kitchen_geometry_effect_path.py` passes **570 pristine-DOL comparisons**. Fixtures exhaust the 60 phase states for both active-scene gates, include geometry and row wrap boundaries, and add 450 randomized cursor cases. The verifier compares event, row/cursor and scene memory; cursor-helper calls; and both effect calls' complete argument registers, floating-point scale and order. Effect and cursor-helper internals are intercepted identically and are outside this path claim.

The candidate is integrated into the original-source build, which succeeds with **227 modules**. Kitchen render verification was refreshed and passes **1,536 cases**. Inventory refresh and 13-input reconciliation pass.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. This is path-level evidence with no routine/byte credit; `Process__10CKitchenSE` remains assembly-backed outside its individually verified paths. The original-source build remains relocatable/nonmatching; no game boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-geometry-effect-path-verification.json` (SHA-256 `7012DBDC89975260CCE4A4E9C9EF4C0B55060D304249A8659546A42632126553`)
- Candidate: `research/kitchen_geometry_effect_path.cpp`
- Linker: `research/kitchen_geometry_effect_path.ld`
- Verifier: `tools/verify_kitchen_geometry_effect_path.py`
- Build object bundle SHA-256: `80FA793BD1AAE5997639DBCBE7F17CFEC7F3CD42A20DC22612E0EBB2DBBBDAB9`
- Build manifest SHA-256: `FB5F24F03A5A20460C52879467049D89F3713DC22015C92935740DA3753FD112`
- The composed freeze-dispatch path (phase 2 through phase 52/26 routes) remains separately verified in checkpoint 280.

## Next work

Recover and compose the remaining Kitchen phase dispatch, idle geometry and event-creation flows into a broader entry candidate. Continue whole-game recovery across player/combat, battle lifecycle, engine/bootstrap, frontend/audio, SDK/runtime and DOL/data layout.
