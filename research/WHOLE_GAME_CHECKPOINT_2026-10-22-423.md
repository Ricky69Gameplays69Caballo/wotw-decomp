# Whole-game checkpoint 423 — func_800916A8, sqrt (0x800810E4)

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Changes (each verifier passes against the pristine DOL)

1. **`func_800916A8`** (244 bytes): searches a four-word table at `0x801EE380` for the handle under interrupt protection (OSDisableInterrupts / OSRestoreInterrupts intercepted), clears the matching word, calls `func_80091544(0)` when all four words are then zero, and returns 1 (else 0). 96 cases (37 hit with the call, 43 hit without, 16 miss); all four bl sites decoded and asserted.
2. **`sqrt`** (248 bytes, entry `0x800810E4`): single-precision square root, ported exactly as the bit-by-bit integer algorithm with the same rounding and exponent handling; special cases (zero, negative, infinity, NaN) follow the original. 96 inputs including zeros of both signs, infinities, NaNs, subnormals, the smallest and largest normals, exact squares and random bit patterns; the result register is compared as its raw 64-bit value. The candidate is `func_800810E4`; the report key is `sqrt` to match the inventory name.

## Build and inventory

- All 117 whole-routine verifiers pass against the current candidate file.
- Run order: sweep, build, Kitchen render, inventory, reconciliation. Inventory: **1,616 / 2,387 functions verified**, 315,100 verified bytes (**38.19% of game code**), 416 assembly fallbacks (445,020 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 38.19%.

## Process note

Rebuilding the inventory without re-running the sweep and Kitchen check left the Kitchen-derived entries stale (the ingest skips reports whose recorded ELF hash no longer matches), and the verified byte total dropped by 984 bytes. Running the full pipeline in order restored it and added `sqrt` correctly. Always run the sweep, build, Kitchen check, then inventory.

Also fixed: the `sqrt` report was first written under a mismatched name (and its ingest line used a different path), so the entry stayed `RECONSTRUCTED_UNVERIFIED` until the key and path matched the inventory.

## Still open

- Hard, skipped under the goal: `PSMTXInverse`, `func_800AE6F4`, `func_800815C8`.
- Next feasible: `func_800A114C` (244, calls `func_800C91D4` and `func_800A0F84`, both verified), then the 256–260-byte group.
- Routines from the unseen 10/21 batch are verified by the sweep; their source has not been reviewed here.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Intercepted callees are not re-executed; hardware (interrupts, MMIO) is modelled only through each verifier's scripted or recorded values.
