# Whole-game checkpoint 228 — event resource predicate

Recovered and integrated `func_800C4220` (128 bytes), the event resource-availability predicate called from event-instance initialization. Differential verification passed 77 pristine-DOL cases covering the global enable gate, negative and valid lookup indices, empty/present records, and available/unavailable resource types. The lookup boundary was intercepted identically; compared call traces, results, full table bytes, saved registers, and stack. Added the source to the original build, which succeeded; whole-game inventory refresh and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2,384
- Complete verified routines: 1,442 (282,836 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 262,420 / 771,668 bytes (34.0069%)
- Assembly fallback: 587 routines / 477,284 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_resource_predicate_candidates.cpp`: `a8d4756de59008e95cc0aabb8f40fb7b2fb74b511dfba7bed27b4baf16b06cde`
- `research/event_bank_resource_predicate_candidates.ld`: `0e1f7898e3bd93b8e6c0e19f3bd4581b910c605fae26453aa4d63e0d1edd38ac`
- `tools/verify_event_bank_resource_predicate.py`: `ee83fee808cb956374a6a164c336de87b90995220811c7308cb2ac611cdcb5e0`
- `tools/build_original.py`: `04ecf7268727201fb3d5c4db56691bf69256a0a7b682aa1d67f617dfa0e25311`
- `build/research/event-bank-resource-predicate-verification.json`: `2aadd814e23904ff77f4fbb7f84c393a2f20abfe2398dba0a84313724ba6dc1b`
- `research/FULL_GAME_PROGRESS.json`: `884685ae387acc1238248e0e9c2af3ea22beba3f6a6df285246db52c8df47c16`
- `research/MERGED_DECOMP_PROGRESS.json`: `7f5476387e470b65f0006d3f554ad552e17347c3794a0cd1739d434b47766bd4`

## Next work

Continue `func_800BD8D0` (2,464 bytes), the event-instance initializer, and its renderer/resource dependencies. Whole-game decompilation remains unfinished.
