# Whole-game checkpoint 284 — Full Kitchen Process entry path

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Composed the complete `Process__10CKitchenSE` entry execution, 2,404 bytes from `0x8006ED28` through the common epilogue at `0x8006F688`. The candidate performs deadline initialization, optional effect reset, water animation and mesh traversal, active-scene geometry/counter/effect updates, idle/randomized geometry, active-player unfreeze scan, and phase 0–4 dispatch using the earlier recovered path sources.

`tools/verify_kitchen_process_full_candidate.py` passes **1,280 pristine-DOL comparisons**: all 256 phase-byte values crossed with four initialization-flag combinations, plus 256 randomized boundary fixtures. It compares affected event/global/effect/renderer/cursor-row/player memory, intercepted helper calls and arguments in order, ABI-preserved registers, and stack state. Helper internals are intercepted identically and outside the source claim.

The candidate is integrated into the original-source relocatable bundle as `ProcessKitchenFullCandidate`. Its report is registered as **full-entry path evidence only**, with no function or byte coverage credit: this candidate still takes an explicit scratch pointer and does not replace the original method's callable ABI. The Kitchen render verifier passes 1,536 cases. Original-source build, inventory refresh, and 13-input reconciliation pass.

Current inventory remains **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The source bundle is relocatable and nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Report: `build/research/kitchen-process-full-candidate-verification.json` (SHA-256 `d05fc4cf9044cce5a55d22f8ce300d2aaa51dcc41988c1f6874409d0cde738aa`)
- Candidate: `research/kitchen_process_full_candidate.cpp`
- Linker: `research/kitchen_process_full_candidate.ld`
- Verifier: `tools/verify_kitchen_process_full_candidate.py`
- Build object bundle SHA-256: `69ef242336df3f6991ce794a0c9d9e584892932a6a03909ed60edd8841c4b07d`
- Build manifest SHA-256: `3998d63ccb0326f00b95cfd1dd72a374f5914ae1a3f00299a2072491a4863bda`
- Inventory: `research/FULL_GAME_PROGRESS.json` and `.md`
- Reconciled inventory: `research/MERGED_DECOMP_PROGRESS.json` and `.md` (13 inputs)

## Next work

Represent the full Kitchen entry composition with the original one-argument method ABI and match its stack-local scratch behavior, then continue renderer integration and the wider player/combat, battle, engine/bootstrap, frontend/audio, SDK/runtime, and DOL/data-layout backlog.
