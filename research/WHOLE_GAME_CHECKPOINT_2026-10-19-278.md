# Whole-game checkpoint 278 — Kitchen phase-3 deadline rearm

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added readable C++ `ProcessKitchenFreezeRearmPath` for the phase-3 countdown/rearm branch at DOL `0x8006F5BC–0x8006F5FC`. It decrements the event countdown byte, clears the phase byte on expiry, reads elapsed game time, selects an FPS-scaled random delay between 20 and 30 seconds, and stores the next deadline.

`tools/verify_kitchen_freeze_rearm_path.py` passes **2,304 pristine-DOL comparisons**. Fixtures exhaust all 256 countdown-byte values with seven FPS boundary values, then add 512 randomized cases. Event memory, elapsed-time/random call ordering, random bounds, and result state are compared. Both helper implementations are intercepted identically, so their internals are outside this path claim.

The candidate is included in the original-source build and registered as verified path-level evidence, with zero routine/byte credit. Original-source build passes with **225 modules**. The hash-dependent Kitchen render suite was refreshed and passes **1,536 cases**. Inventory refresh and 13-input reconciliation pass.

Current inventory: **1,485/2,385 routines**, **293,828/965,056 total code bytes**, **273,412/771,668 game-specific bytes (35.4313%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `Render__10CKitchenSE` remains a 984-byte unverified candidate. The original-source build remains relocatable/nonmatching; no game boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-freeze-rearm-path-verification.json` (SHA-256 `474BD0ECEF3BCA2B1087C3C142242E6B26A4064C9840C475091C1AB3B066A820`)
- Candidate: `research/kitchen_freeze_rearm_path.cpp`
- Linker: `research/kitchen_freeze_rearm_path.ld`
- Verifier: `tools/verify_kitchen_freeze_rearm_path.py`
- Build object bundle SHA-256: `84B1B2724168DBDE6BFF261CE8936EFB75B888B65A2DC2ABABC07DF0A1F2BCA2`
- Build manifest SHA-256: `224CF234D3F8C118FC606E5E0887095245E6E2601E0FF59510C78C9D2DA70CAA`
- Related Kitchen paths remain individually verified and path-only; full `Process__10CKitchenSE` is still assembly-backed.

## Next work

Recover the phase-4 phase-byte update and phase-2 scale curve, then map the remaining branches of `Process__10CKitchenSE` into a composed full-entry candidate with explicit dependency coverage. Continue across player/combat, battle, bootstrap, frontend/audio, SDK/runtime, and DOL/data layout.
