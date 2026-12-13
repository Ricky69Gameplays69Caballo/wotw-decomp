# Whole-Game Decompilation Checkpoint 188 — 2026-10-19

## Completed

Recovered and integrated `func_800CCB84` (76 bytes), an interrupt-protected menu field update. It disables interrupts, stores the low 16 bits of the selection at record offset `0x148`, sets bit 3 of the word at offset `0x1C`, then restores the prior interrupt state. Differential comparison passed 256 deterministic DOL cases over the complete 0x200-byte record; both calls use the original verified OS interrupt routines. The stack and restored MSR were checked. Original-source relocatable build, inventory generation, and 13-input reconciliation succeeded. The DOL is not yet matching.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1404
- Verified code: 275564 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 255148/771668 bytes (33.0645%)
- Assembly fallback: 622 routines / 484556 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800CCB84_candidates.cpp` SHA-256: `41bf3067c41e11cf2817e43b19716d65d8f9ab2d7ce7c914af19a19b9adb4dff`
- `research/func_800CCB84_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800CCB84.py` SHA-256: `d10ced35c71a37841e39df3936dc8084a1e1a5513180f0ed75049229a9df9127`
- `tools/build_original.py` SHA-256: `4d221e7e4a4b6abb2b575b214fc4e3ea73218341e35e3c629d754208a20dee70`
- `tools/build_full_game_inventory.py` SHA-256: `daa05626c962bfadf1d8db290b310d24eb3178cf507f9408cfcb1a068ea130b8`
- `build/research/func-800ccb84-verification.json` SHA-256: `6ebf4a6577526a48f1cf948e0755d0a2d4d216834077e58e25ee72ce000eb94f`
- `build/original-build/original_recovered_all.o` SHA-256: `4267633b02a0a0daa76d291d49473c846378a40db99f44a4e1d247a2cd561185`
- `build/original-build/original_build_manifest.json` SHA-256: `3e33b7a45827c9a3399b0a71409be012dff759b336fb8b67712b7109e6909227`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `a8b34a748a8f690bb3fcb2d6501de7ea118699b3473ca20be8a3fa590445594e`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `b6a3b87561bb5afb25a8ef5744ea7e31f617fe60cf1e4472ab231b5efdb5309e`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `14c1e72787a302c349ee8f314a6408906e8730a04dac442b5cfeb6fe8f0e8f59`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
