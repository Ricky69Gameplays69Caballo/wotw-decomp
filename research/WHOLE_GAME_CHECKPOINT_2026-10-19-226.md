# Whole-game checkpoint 226 — event reset helper

Recovered and integrated `func_800BE270` (160 bytes), which applies an event mode to an item and recursively walks the registered event list for the sentinel input. Differential verification passed 46 pristine-DOL cases covering null and ordinary pointers, both state-gate outcomes, empty/populated recursive lists, and varied modes. Compared helper traces, event and item memory, saved registers, stack, and return values.

The creator `func_800BD4F0` now runs the composed reset helper directly; its verifier passed 76 cases after removing the helper interception. Revalidated the event loader (75), dispatcher (68), worker (66), cleanup (87), initializer (32), and instance constructor (78). Original-source build and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2,384
- Complete verified routines: 1,440 (282,636 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 262,220 / 771,668 bytes (33.9809%)
- Assembly fallback: 589 routines / 477,484 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_loader_candidates.cpp`: `8a178e8ab10342a5c2d6d4d1b6fe66ce40a437617b30a20bf84b944253e9d1d4`
- `research/event_bank_loader_candidates.ld`: `b3d9b283f3400d901a6a2abf55b1d5030e48bed04fc87eee359fc2aba2571647`
- `tools/verify_event_bank_be270.py`: `ee0060f5fc74757fa5a56d93423f5b972ea804db3a858d8f61d83cad7c1b728c`
- `tools/verify_event_bank_create.py`: `7b4dd8df9ab37afab5bfee0b60d9ed7a77d732f0b63901642c3fcfa6baabdc9e`
- `build/research/event-bank-be270-verification.json`: `54395edcaa039843184e2625a4f52ea127ec3a1f262ead3fcbc0b2653d6b57f2`
- `build/research/event-bank-create-verification.json`: `2cd45ec1b3e183715ba3b11ca7c5e41a4f525e0660e8086e7cba65640b5d0f5d`
- `research/FULL_GAME_PROGRESS.json`: `364f27ae8cd302555c318d31d106b293bab7dc0a028f9f90932cab7d17b0ed15`
- `research/MERGED_DECOMP_PROGRESS.json`: `0ce4c2d3484fb4c9f56116363f5241a31184fe664386df450ff8dd2ec0ea28ff`

## Next work

Continue recovery inside `func_800BD8D0` (2,464 bytes), the event-instance initializer, using the now-verified reset helper and the remaining directly called helpers. Whole-game decompilation is unfinished.
