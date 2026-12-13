# Whole-game checkpoint 279 — Kitchen render routine verification

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Refreshed the full-routine differential for the existing readable `Render__10CKitchenSE` candidate after the original build and inventory integration changed the verifier's tracked source hashes. The current `tools/verify_kitchen_render.py` report is now accepted by the live inventory as routine-level evidence, restoring **984 bytes and one routine** to verified coverage.

The verifier passes **1,536 pristine-DOL comparisons**, exhausting 256 counter values for six phase states. It compares event/table memory, renderer calls and arguments/order, stack/SDA/LR, saved GPR/FPR and preserved CR. The two renderer dependencies are intercepted identically, so their internals are outside this routine claim.

The original-source bundle remains current and succeeds with **225 modules**. Inventory refresh and 13-input reconciliation pass.

Current inventory: **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `Process__10CKitchenSE` remains assembly-backed apart from its separately recorded verified paths. The original-source build remains relocatable/nonmatching; no game boot/play validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-render-verification.json` (SHA-256 `5C21FEEA91ECEFC4E6CFBBCE962C920CE00A9ABEF4BEEE11A53ABA00CD3DFF35`)
- Candidate: `research/kitchen_render_candidate.cpp`
- Verifier: `tools/verify_kitchen_render.py`
- Candidate ELF SHA-256: `0bebecf8c4a035086e34051f1208a0e8059b80b92d934fb1e7b414592b2d5000`
- Build object bundle SHA-256: `84B1B2724168DBDE6BFF261CE8936EFB75B888B65A2DC2ABABC07DF0A1F2BCA2`
- Build manifest SHA-256: `224CF234D3F8C118FC606E5E0887095245E6E2601E0FF59510C78C9D2DA70CAA`

## Next work

Recover the remaining `Process__10CKitchenSE` dispatch and phase-4 update, then compose verified paths into a full-entry candidate with explicit dependency coverage. Continue whole-game recovery across player/combat, battle, engine/bootstrap, frontend/audio, SDK/runtime, and DOL/data layout.
