# Whole-Game Decompilation Checkpoint 191 — 2026-10-19

## Completed

Recovered and integrated `func_800C45A4` (76 bytes), a front-end resource-release wrapper. It returns without calls for a null object or a zero resource pointer. Otherwise it calls `func_800CCB28(resource, 1)`, then `func_800CEC64(resource, object[0x8C])`. Differential verification passed 256 DOL cases, comparing the full 0x100-byte object, call count/order/arguments and machine state. Both callees were intercepted identically in original and candidate runs. The original-source relocatable build succeeded, inventory marked the routine complete, and 13-input reconciliation passed. The full executable remains unmatched.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1407
- Verified code: 275780 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 255364/771668 bytes (33.0925%)
- Assembly fallback: 619 routines / 484340 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800C45A4_candidates.cpp` SHA-256: `bbe7df6a0dcc421a64eeccabaf4b08fd4f2cf58ad5703754fefa8b9c8b172e8b`
- `research/func_800C45A4_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800C45A4.py` SHA-256: `451d0b296497cfc0dd82feaeb4e1a53b264d6790a5a4013b6799de3959d285a5`
- `tools/build_original.py` SHA-256: `04152b3a193d54445ef1578eaabf4a95328eebddb22d09ef5adadbabb7cb4928`
- `tools/build_full_game_inventory.py` SHA-256: `3688f017d1c321df854335ce0733d2dbd3f3bc8e8c75a72553e25235d844fc23`
- `build/research/func-800c45a4-verification.json` SHA-256: `325f0ebf0b06f51bf313303be96476a59fa12fe53d8134271923012f21a5a23c`
- `build/original-build/original_recovered_all.o` SHA-256: `520a43991ba12bef540897bd0b15caf0b9bbf9f1f7649a9d260d0542b5da48b8`
- `build/original-build/original_build_manifest.json` SHA-256: `5f49d75b30481237206351cf7d6d69cd0287bb82b603bb3238f9dae0cfaf1462`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `da4dce14af5fa3f0a1ba251382b2e4b3639cb6e1fe8eae9dfaca49d6ce1236a7`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `13115e396da920150194e63ae0b932098b2167453060b627a6659de868ac8373`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `d9d709fe1028a95e66c595f3fb6839e453f3544fec8e294707a7902dcba24c25`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
