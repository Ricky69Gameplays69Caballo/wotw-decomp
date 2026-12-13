# Whole-game checkpoint 227 — bounded random selector

Recovered and integrated `func_800BED5C` (72 bytes), the bounded random selector used by the event-instance initializer. Differential verification passed 68 cases with the RNG boundary intercepted identically, covering equal endpoints, unsigned wrap, randomized bounds and RNG values. The event-bank suite was rerun after adding the function: reset helper (46), creator (76), instance constructor (78), loader (75), dispatcher (68), worker (66), cleanup (87), and initializer (32) all passed. Original-source build and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2,384
- Complete verified routines: 1,441 (282,708 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 262,292 / 771,668 bytes (33.9903%)
- Assembly fallback: 588 routines / 477,412 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_loader_candidates.cpp`: `f620088f159cb5ee0925af544b964374e5eedc608516ea4a942caf8e4fbc1601`
- `research/event_bank_loader_candidates.ld`: `38a836b006942fb5b281177c246d8c391172e3676234110f3acdf9797830bc84`
- `tools/verify_event_bank_bed5c.py`: `0a015a33b8fbc6ac67b9ca180a9e90764ec79f11f20ca1a152183ef1f26ba63e`
- `build/research/event-bank-bed5c-verification.json`: `53de84b461ede8954d1daffbad1817a4bbbb1595f93d8394e3a3325981140366`
- `research/FULL_GAME_PROGRESS.json`: `f79a3b59d0f6fa8ef92ada711ed1f792bea3418c683125a524e95dbb4347cc1c`
- `research/MERGED_DECOMP_PROGRESS.json`: `72042bb98af5ff7de47101a4595a1fed0204ccac64e475bd91a9f0d75b172692`

## Next work

Continue `func_800BD8D0` (2,464 bytes), the event-instance initializer. `func_800BE270` and `func_800BED5C` are now verified dependencies. Whole-game decompilation is unfinished.
