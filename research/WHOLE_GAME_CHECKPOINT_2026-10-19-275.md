# Whole-game checkpoint 275 — Kitchen freeze-scale interpolation

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added readable C++ `ProcessKitchenFreezeScalePath` for DOL `0x8006F450–0x8006F4D0`. It copies the current freeze-effect scale into the previous-scale field, interpolates the current scale from the event phase byte, increments the 8-bit phase counter, and selects the transition block at `0x8006F4D0` when the updated counter reaches `0x34`; otherwise it continues at `0x8006F59C`.

The pristine-DOL differential passes **1,280 cases**, covering all 256 byte values for the phase counter with varied current/previous scales, plus randomized float fixtures. It compares event/effect-system memory and exact route selection. The path has no helper dependencies. It does not verify the subsequent state-2 branches or enclosing `Process__10CKitchenSE` routine.

Added the source to the original-source build and the inventory's verified path list with zero function/byte credit. Build passes with **222 modules**. Kitchen render differential was refreshed against the current script hashes and passes **1,536 cases**. Inventory refresh and 13-input reconciliation pass.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The original-source build is relocatable and nonmatching; no boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-freeze-scale-path-verification.json` (SHA-256 `F56A76171FCF46C51E80718C64A150A05656AECEE721D87DDCB7A91DDBD60EFC`)
- Candidate: `research/kitchen_freeze_scale_path.cpp`
- Linker: `research/kitchen_freeze_scale_path.ld`
- Verifier: `tools/verify_kitchen_freeze_scale_path.py`
- Build object bundle SHA-256: `1ABE6D47719E0B25F66788DECA605A8E44FA7A096F5BB9B9F6B28B87FCF62E7C`
- Build manifest SHA-256: `C88F9F7E39A234A7A0F22837D92CCDE1E4D5DEB8ECFFD5C7418DB10E15AC8FE3`
- Adjacent Kitchen path segments remain separate: countdown expiry (1,324 cases), idle-to-countdown (525), and idle geometry updates (448).

## Next work

Recover the subsequent freeze phase-52 transition and time/camera/audio branches in `Process__10CKitchenSE`, then compose the recovered paths into broader entry-level coverage. Continue the whole-game recovery across player/combat, battle, engine/bootstrap, frontend/audio, SDK/runtime, and DOL/data layout, keeping path-only and full-routine evidence distinct.
