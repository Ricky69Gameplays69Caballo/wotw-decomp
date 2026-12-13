# Whole-game checkpoint 274 — Kitchen countdown expiry

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Added readable C++ `ProcessKitchenCountdownExpiryPath` for the next contiguous Kitchen event branch, DOL `0x8006F390–0x8006F450`. It predecrements the countdown byte with 8-bit wrap, transitions into state 2 when it reaches zero, writes the effect-system parameters, creates the freeze effect, and conditionally stops the prior event and starts replacement sound/music.

`tools/verify_kitchen_countdown_expiry_path.py` passes **1,324 pristine-DOL cases**. All 256 countdown byte values were tested against four prior-audio-handle states, plus 300 randomized cases. The verifier compares event/effect-system memory, stack scratch bytes, CreateEffect register/FPR arguments, dependency call ordering, optional audio stop/reset, and sound/music calls. Dependency internals are intercepted identically and excluded from this path claim.

The path candidate is included in the original-source build. The build passes with **221 modules**. Kitchen render verification was refreshed for current source/build/inventory hashes and passes **1,536 cases**. Inventory refresh and 13-input reconciliation pass. The inventory lists this as a verified path segment with **zero routine and byte coverage credit**; full `Process__10CKitchenSE` remains assembly-backed.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The relocatable original-source bundle is still nonmatching; no game boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-countdown-expiry-path-verification.json` (SHA-256 `F056DFDE0F7EC42FC1B5FC6744D8851FE75996D9FFD08BD380F4640E867CABEF`)
- Candidate: `research/kitchen_countdown_expiry_path.cpp`
- Linker: `research/kitchen_countdown_expiry_path.ld`
- Verifier: `tools/verify_kitchen_countdown_expiry_path.py`
- Build object bundle SHA-256: `92B8C937F08AC82186A8FBA04A863C8DCFFCE72CC2527506CD6B52991B6A65AC`
- Build manifest SHA-256: `690707BACBC5E1D192A138B71B90FFC67D9F95E16C0F074483557D6C7B00DAA1`
- Related Kitchen segments remain independently verified: idle-to-countdown (525 cases), idle geometry writes (448 cases), animation/mesh/counter paths, and player unfreeze sweep.

## Next work

Recover and verify the subsequent freeze-state time/animation and player/camera/audio branches of `Process__10CKitchenSE`, then compose the recovered pieces in a full-entry candidate with explicit dependency coverage. Continue the whole-game task across player/combat, battle, engine/bootstrap, frontend/audio, runtime, and DOL/data layout. Keep path-level, whole-routine, instruction-match, and full-DOL claims separate.
