# Whole-game checkpoint 420 — func_80091C70 verified; func_800C93EC strncmp; inventory duplicate fix

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Changes

1. **`func_80091C70`** (SI channel status, 212 bytes): candidate from checkpoint 419 now has its verifier, `tools/verify_whole_routine_func_80091c70.py`. It passes 96 pristine-DOL comparisons (27 zero, 69 one), with OSDisableInterrupts and OSRestoreInterrupts intercepted at decoded call sites (0x80091C94, 0x80091CD8), the 0xCC page mapped, and the SI status word randomized.
2. **`func_800C93EC`** (strncmp, 224 bytes): added to `research/whole_routine_candidates.cpp` as a byte loop with the same results as the original's word fast path. `tools/verify_whole_routine_func_800c93ec.py` passes 96 comparisons (47 zero, 49 nonzero) across all four alignments, counts 0 to 40, and strings that terminate, differ, or run past the count.
3. **Inventory duplicate fix.** `tools/build_full_game_inventory.py` had two duplicated ingest lines (`func_80091c70` and `func_800C454C`). Removing the second copy of each dropped the verified count from 1,607 (312,900 bytes) to 1,606 (311,916 bytes), so the duplicates had been double-counting. The count is 1,607 again after adding the `func_800C93EC` ingest.

## Routines I did not write in this conversation

Between the interruption and this session's sweep, the candidate file `research/whole_routine_candidates.cpp` (last written 10/21 9:41 PM) gained candidates for `func_80084A40`, `func_800C835C`, `func_800C2EE8`, `func_800A05F0`, `func_800B55A4`, `func_800C11A4`, `func_8009E2C0`, `func_8009EA74`, `func_8009E9D8`, `func_800AD0EC`, `func_80088140` and `func_800AD198`, with twelve matching verifiers dated the same day. The sweep passes all of them against the pristine DOL. Their candidate source has not been reviewed in this conversation. `func_80088140` is now listed at 44 bytes, which fixes the sizing note in checkpoint 419.

## Build and inventory

- All 109 whole-routine verifiers pass against the current candidate file.
- Run order: build, Kitchen render, inventory, reconciliation.
- Inventory: **1,607 / 2,387 functions verified** (the total moved from 2,385 to 2,387 in the unseen update), 312,140 verified bytes (**37.80% of game code**), 424 assembly fallbacks (446,996 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.80%.

## Open

- Hard, skipped for this goal: `PSMTXInverse` (float matrix), `func_800AE6F4` (stack-local iterator, needs stack-record modelling). Both are on or near the hard list.
- Next feasible fallbacks, by the re-rank: `func_800C9264` (236), `func_800815C8` (236), `func_800C1A10` (240), `func_8001FC80` (244), `func_800916A8` (244), `func_800A114C` (244), `sqrt` (248), `func_800897C8` (252), `func_8008E9F0` (256), `func_800C2DE8` (256).

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees are not re-executed; hardware (SI, CARD, GX, interrupts) is modelled only through the scripted or recorded values in each verifier.
