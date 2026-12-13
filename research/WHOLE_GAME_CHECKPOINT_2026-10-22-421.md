# Whole-game checkpoint 421 — six routines recovered (skip-hard goal)

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Changes (each with a verifier that passes 96 pristine-DOL comparisons)

1. **`func_800C9264`** (memmove, 236 bytes): backward copy when source < destination < source + count, forward otherwise; returns the destination. 96 cases with overlaps in both directions (32 backward, 64 forward).
2. **`func_800C1A10`** (240 bytes): builds eight halfwords from an argument record and two doubled values, then calls `func_800CCB84`, `func_800CCC90`, `func_800CCA64` and `func_800C1B00` on a record pointer from a slot table. Returns `0x80204E1C + slot * 0x98` or 0. The four callees are intercepted with all argument registers recorded (the `func_800CCC90` parameter array by contents; the `func_800C1B00` scratch argument is uninitialized, so it is not compared). 96 cases (33 zero, 63 record).
3. **`func_8001FC80`** (244 bytes): loops over four entries, dispatching on the signed mode byte to `func_80010700` with a mode-dependent constant (modes 0–3; others skipped). 96 cases (84 with calls, 12 without). Callee intercepted; both bl sites decoded.
4. **`func_800897C8`** (252 bytes): first-fit allocator with split (remainder of at least 0x40 bytes) and unlink, then pushes the block onto the allocated list and returns block + 0x20. 96 cases (40 none, 30 split, 26 whole).
5. **`func_800C93EC`** (224 bytes, strncmp) and **`func_80091C70`** (212 bytes, SI status): see checkpoint 420.

## Hard list

- `func_800815C8` (236 bytes): sibling of `func_800816B4`, fused `fmadds`/`fmsubs` with a `fctiwz` range check. Added to `research/HARD_ROUTINES_LIST.md`.

## Build and inventory

- All 113 whole-routine verifiers pass against the current candidate file.
- Run order: build, Kitchen render, inventory, reconciliation.
- Inventory: **1,612 / 2,387 functions verified**, 314,096 verified bytes (**38.06% of game code**), 420 assembly fallbacks (446,024 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.06%.
- Duplicate ingest lines: none. (Two had been double-counting earlier; see checkpoint 420.)

## Still open

- Hard, skipped under the goal: `PSMTXInverse`, `func_800AE6F4`, `func_800815C8` (and the rest of `research/HARD_ROUTINES_LIST.md`).
- Routines from the unseen 10/21 candidate batch (`func_80084A40`, `func_800C835C`, `func_800C2EE8`, `func_800A05F0`, `func_800B55A4`, `func_800C11A4`, `func_8009E2C0`, `func_8009EA74`, `func_8009E9D8`, `func_800AD0EC`, `func_80088140`, `func_800AD198`) are verified by the sweep but their source has not been reviewed here.
- Next feasible fallbacks: `func_800916A8` (244, calls OS interrupts and `func_80091544`), `func_800A114C` (244, calls `func_800C91D4`, `func_800A0F84`), `sqrt` (248), `func_8008E9F0` (256), `func_800C2DE8` (256).

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees are not re-executed; hardware is modelled only through the scripted or recorded values in each verifier.
