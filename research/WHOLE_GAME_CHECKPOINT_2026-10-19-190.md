# Whole-Game Decompilation Checkpoint 190 — 2026-10-19

## Completed

Recovered and integrated `func_800C84BC` (72 bytes), a front-end global-context dispatch wrapper. It loads context from `0x802594CC`, forwards it with the caller's argument to `func_800C8434`, and returns the callee's result. Differential verification passed 256 cases, checking global load, argument order, one dispatch, return propagation, stack/SDA preservation, callee-saved GPRs and MSR. The callee was intercepted consistently in both DOL and candidate runs. Original-source relocatable build, inventory and 13-input reconciliation succeeded; a matching DOL remains unfinished.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1406
- Verified code: 275704 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 255288/771668 bytes (33.0826%)
- Assembly fallback: 620 routines / 484416 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800C84BC_candidates.cpp` SHA-256: `0c7b4362b50cc7705a2c6efa94924c6bad89bb306155b6d81d0d734fd4e3fd90`
- `research/func_800C84BC_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800C84BC.py` SHA-256: `c69f3e0afffc2b48982b9387d78e4e667299659519da02ea301c4dac888a1fdb`
- `tools/build_original.py` SHA-256: `006d8835ed9bd744b620a19b3697ab2c6d277ff25b72e79843a7162c7f6492ea`
- `tools/build_full_game_inventory.py` SHA-256: `f7bc7697d153cb0522bd878d5173e7b5d8b4bf59b42aab833acd397680fa2f62`
- `build/research/func-800c84bc-verification.json` SHA-256: `a87aa69d642c9f3bf7fc947a54e8eeb0906be336b7bc70fdecfb61998f1e3441`
- `build/original-build/original_recovered_all.o` SHA-256: `08850f5b5648f1196a3bec58115cafb8262a7e94e1337df146d169d45ab33d16`
- `build/original-build/original_build_manifest.json` SHA-256: `f56473ef0d48ff8d623cad6c51a783c4724530cf943cc92e119059d555d25120`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `f2b1d5194499eb30a98ea7361e58b331cd46700afa2e1fc079f0dd2892b146d4`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `fa7a90ca840436cb1c6777ab8b467db003a27cb23160bbe8361fbf434cc97bad`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `53286eb1500cc1426c2552b606552c855ea719b3ff6325727f2da5768343cc24`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
