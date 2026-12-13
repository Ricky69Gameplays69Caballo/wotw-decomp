# Whole-game checkpoint 285 — Verified Kitchen Process routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Converted the complete Kitchen `Process__10CKitchenSE` reconstruction to the original one-argument symbol. A small PowerPC ABI adapter allocates the DOL's 0x70-byte frame and passes the exact `entry_SP - 0x48` scratch slot to the readable C++ body. The body composes the previously recovered deadline/effect initialization, water animation, three-mesh traversal, geometry/counter/effect update, idle/random geometry, unfreeze scan, and phase 0–4 dispatch. The original DOL assembly remains as reference/fallback source; the candidate symbol is included in the original-source bundle.

`tools/verify_kitchen_process_full_candidate.py` passes **1,280 pristine-DOL comparisons** across every phase byte and all four initialization-flag combinations, plus 256 randomized fixtures. It compares affected event/global/effect/renderer/cursor-row/player memory, ordered helper calls and arguments, preserved registers, and final stack. Intercepted dependencies are listed in the report: the four composed Kitchen path functions, `ResetTextures__10CKitchenSEb`, `func_800B1B00`, `func_800B1EC4`, `PSR_ReturnGeometryFromID`, `RandomGeometryOffset__Fv`, `UnFreezePlayer__11CPlayerAnim`, `TIME_GetElapsedGameTime__Fv`, `BoundedRandom__FUlUl`, camera add/remove, effect creation, and audio event/sound/music helpers. Those helper internals are outside this function's source claim.

The original-source relocatable build succeeds with **230 modules**. `tools/verify_kitchen_render.py` passes **1,536 cases**; full inventory and 13-input reconciliation pass. Inventory now credits **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The original build remains relocatable and nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Verification report: `build/research/kitchen-process-full-candidate-verification.json` (SHA-256 `291619934a5bf1232e122d25f1f4e2850d41b303ab66838807bd4dfbeb189f0e`)
- Candidate: `research/kitchen_process_full_candidate.cpp` (SHA-256 `010b22804a4dcd7367bf5b6e12dde97f56c9a5fcd263307e7bd2f91266a0e15f`)
- Candidate linker: `research/kitchen_process_full_candidate.ld` (SHA-256 `963f27f636b4d843609c0fb06153f46960011753dea41fad65244fcd6e96ee0e`)
- Verifier: `tools/verify_kitchen_process_full_candidate.py` (SHA-256 `6babb98d61cb67ec3211751cc7003692b1460caefeda317d37fa50c2f2e8c5e0`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `cf0840cf6519160abcaed539ef437c0affb0c8876ec6d1a1b780df4579ce66b2`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `55f982720052d7dd679e6c8521842333516d62d13e80054fece6c7cb843f5233`)
- Original-source build manifest: `build/original-build/original_build_manifest.json` (SHA-256 `d55780a56955b75429cbe06ccbcbeea8ceabee2c2947d07a0e25097419bbb8aa`)
- Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).

## Changed paths since checkpoint 284

- `research/kitchen_process_full_candidate.cpp`
- `research/kitchen_process_full_candidate.ld`
- `tools/verify_kitchen_process_full_candidate.py`
- `tools/build_full_game_inventory.py`
- `build/research/kitchen-process-full-candidate-verification.json` and candidate ELF/objects
- `build/research/kitchen-render-verification.json` and its candidate ELF/objects
- `build/original-build/original_recovered_all.o`
- `build/original-build/original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-285.md`

## Next work

Compose the already verified target-selection/control-flow paths for the 10,312-byte player-combat routine `func_8004AFAC`; it remains a large assembly fallback. Continue the renderer caller/arena chain and the broader battle, engine, frontend/audio, SDK/runtime, and original DOL layout backlog.
