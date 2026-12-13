# Whole-game checkpoint 347 — func_8008E980 whole routine

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 112-byte routine `func_8008E980(object)` to `research/whole_routine_candidates.cpp`. While `object+0x2F4` holds a waiter, it reads the successor at `waiter+0x10`, clears the successor's `+0x14` back pointer (or `object+0x2F8` at the tail), stores the successor as the new head, clears the waiter's `+0xC` and `+0x8` fields, and wakes the waiter with `OSWakeupThread` at `0x8008DEAC`. The loop re-reads the head each iteration.

## Verification

`tools/verify_whole_routine_func_8008e980.py` passes **400 pristine-DOL comparisons**. Each case randomizes the 0x300-byte object and a 5-node region, builds a waiter list of 0 to 5 nodes in random order with random fields and a random `object+0x2F8`. `OSWakeupThread` is intercepted at its call boundary; the ordered waiter arguments and the full object and node memory are compared after each run. The call target is decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-8008e980-verification.json`

An attempted address of `0x8008E4AC` was wrong (the subtraction was mistaken); the verifier's branch decode caught it before any pass was recorded, and the candidate and verifier were corrected to `0x8008DEAC`.

## Build and inventory

- All 28 whole-routine verifiers were re-run against the changed candidate file and pass. (Checkpoint 346 stated 28; the run that included 80824 printed 27, so the count of 28 applies from this checkpoint on.)
- Inventory: **1,524 / 2,385 routines verified**, 300,712 verified bytes (**36.32% of game code**), 506 assembly fallbacks (459,408 bytes).
- Original-source build succeeds. Kitchen render verification passes 1,536 cases. 13-input reconciliation passes at 36.32%.
- **Run order matters.** The inventory reads results written by the Kitchen render verifier. Inventory runs made before `verify_kitchen_render.py` in the same pass showed 872 fewer verified bytes (299,728 for this pass). Running the build, then Kitchen, then the inventory, then reconciliation gives the expected totals. The procedure below is the one to follow.
- Pristine DOL SHA-1 re-checked: unchanged.

## Procedure for the next checkpoint

1. Run every whole-routine verifier (`tools/verify_whole_routine_func_*.py`).
2. `tools/build_original.py`.
3. `tools/verify_kitchen_render.py`.
4. `tools/build_full_game_inventory.py`, then `tools/reconcile_decomp_progress.py`.
5. Read `Verified:` from the inventory output; it should match the expected total for the routine count.

## Open note

A scan of `build/research/*.json` shows several older suite reports whose recorded source hashes no longer match: `research/player_candidates.cpp`, `research/collision_candidates.cpp`, `research/player_combat_paths.cpp`, `research/environment_render_paths.cpp`, `research/audio_stream_helpers_candidates.cpp`, and the tools `verify_player.py` and `build_full_game_inventory.py`. The ingest skips reports with stale hashes, so these suites do not count until their verifiers are re-run. The whole-routine reports are all current. This is not new in this checkpoint, but it is the largest unexamined source of possible undercounting.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `OSWakeupThread` is intercepted, so its scheduler effects are not verified.

## Next work

- The 112-byte group is complete. `func_8008BC40` (112 bytes) is in the OS range.
- Re-run the stale older suites listed above, with the run order in the procedure.
- Still deferred: `func_8007EDB8` (`r12` return), `func_800ABFD0` (MMIO), `func_800C9198` (`OSPanic`), `func_800B6178` (varargs), `func_8008BCB0` (MMIO), `func_800BAAA4` (stack arguments), `func_800C9F28` (MMIO), `func_800CB8E4` (DSP/AI), `func_800BF25C` (needs `func_800BF4C4`).
