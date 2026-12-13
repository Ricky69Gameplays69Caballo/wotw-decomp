# Whole-Game Decompilation Checkpoint 185 — 2026-10-19

## Completed

Recovered and integrated `func_800C43D4` (64 bytes), which returns zero when the runtime-enable global is zero and otherwise returns whether the first table slot is active. The DOL's initialized loop counter and branch condition visit one slot; the reconstruction preserves this observed behavior. Differential verification passed 128 combinations of enable-word and slot values with the correct SDA base, checking the result, stack and SDA preservation. The original-source relocatable build succeeded, the inventory marked the routine verified, and 13-input reconciliation succeeded. No matching DOL has been produced.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1401
- Verified code: 275340 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 254924/771668 bytes (33.0355%)
- Assembly fallback: 625 routines / 484780 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800C43D4_candidates.cpp` SHA-256: `eefda038ec61d0fe9b3db4c5ab76b776426373f145d5f75f8eb9dbec473cb741`
- `research/func_800C43D4_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800C43D4.py` SHA-256: `afb3713dd8b4327f835f8243410b3f7f7d6948316255da6c784e044da04346ff`
- `tools/build_original.py` SHA-256: `afe52fdca4aed1132fa0b24fcbf579d9edc134a9827aaa2162a75e81b2e86c5a`
- `tools/build_full_game_inventory.py` SHA-256: `ef56021e463839a69c4c1169e66ba1ff64b8ca6b94e3097faf33c3ad5cf88333`
- `build/research/func-800c43d4-verification.json` SHA-256: `357d3fe1ee5e3fbed508d6a5bb345d65577379345ee9b7acc8757f6c76cd995f`
- `build/original-build/original_recovered_all.o` SHA-256: `1bf42e780c156c25bc5efe5c93858dcaa5d4f7126621a6b93f6ec9b18ce16930`
- `build/original-build/original_build_manifest.json` SHA-256: `82258c35c672bf7d7cf517aab20d8658857b6349dbd3f9ae2c3d546789c55527`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `62cb70097f33bbb126b7c26353db2c1e658ae13a3e27c90aefffb3991358d402`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `794f304c5e6d7ad02fb2592fe7803426994e0cb92431308e199d757a287640d2`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `e8488229f3cf44f8e6edf00b9a5da236f48ab1daa921f350937d6d101c62e235`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
