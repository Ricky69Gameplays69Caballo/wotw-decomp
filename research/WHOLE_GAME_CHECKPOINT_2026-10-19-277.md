# Whole-game checkpoint 277 — Kitchen phase-4 timer expiry

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added readable C++ `ProcessKitchenFreezeDelayExpiryPath` for the phase-4 timer branch at DOL `0x8006F600–0x8006F674`. It decrements the 32-bit event timer, enters phase 3 and sets its phase byte when the timer expires, resets the effect-system transition word, and conditionally starts replacement level sound/music when no prior audio handle is active.

`tools/verify_kitchen_freeze_delay_expiry_path.py` passes **1,039 pristine-DOL comparisons**. Fixtures cover timer values 0–256, signed/unsigned boundaries, wraparound, prior audio handle conditions, and randomized cases. Event/effect-system memory, scratch bytes, return path, and sound/music arguments/order are compared. Audio helpers are intercepted identically; their internals are outside the path claim.

The candidate is included in the original-source build and recorded as verified path-level evidence, with zero routine/byte coverage credit. Original-source build passes with **224 modules**. The hash-dependent Kitchen render suite was refreshed and passes **1,536 cases**. Inventory refresh and 13-input reconciliation pass.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The original-source build remains relocatable/nonmatching; no game boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-freeze-delay-expiry-path-verification.json` (SHA-256 `EC6175BB0995DBD60BD91F34B20F3F7F01E795D5E092F7F9E126482BC3B1736E`)
- Candidate: `research/kitchen_freeze_delay_expiry_path.cpp`
- Linker: `research/kitchen_freeze_delay_expiry_path.ld`
- Verifier: `tools/verify_kitchen_freeze_delay_expiry_path.py`
- Build object bundle SHA-256: `910B0CB55D89A70B4C02197A13A52E7A15FB66762372B86CE5E5C12DD5ECCA78`
- Build manifest SHA-256: `DD7F4AFC3CCA9ADE73C81AAD76A6D8702EF6DF81BEA858B9BACF24908B3C1A61`
- Related paths remain separate: freeze phase-52 player/camera transition (477 cases), freeze-scale interpolation (1,280), countdown expiry (1,324), idle-to-countdown (525), and idle geometry updates (448).

## Next work

Recover the remaining phase-3 rearm/randomized deadline path, phase-4 phase update, phase-2 scale curve, and rest of `Process__10CKitchenSE`; compose recovered blocks into broader entry-level coverage without overstating a path result as full-routine recovery. Continue across player/combat, battle, bootstrap, frontend/audio, SDK/runtime, and DOL/data layout.
