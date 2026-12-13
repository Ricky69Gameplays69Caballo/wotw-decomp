# Whole-Game Decompilation Checkpoint 195 — 2026-10-19

## Completed

Recovered and integrated `func_800C16A0` (60 bytes), a diagnostic gate and error-report reset routine. When the SDA global at `0x80259730` is nonzero, it calls the diagnostic printer with format string `0x800F9304`, then executes `func_800C191C`, which resets the associated report state block. Differential verification passed 256 DOL cases across zero and nonzero global values; it checked the print call and format/variadic CR1 context, the real reset helper's complete 0xF0-byte memory effects, stack/SDA and callee-saved GPRs. The print service was intercepted consistently; the reset helper executed from the DOL in both runs. Original-source relocatable build, inventory and 13-input reconciliation succeeded; the whole DOL remains unmatched.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1411
- Verified code: 276084 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 255668/771668 bytes (33.1319%)
- Assembly fallback: 615 routines / 484036 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800C16A0_candidates.cpp` SHA-256: `1faf40d4cf0c1eb8edb545b2e5b3910c01fcfa23aa377b4212325241e584cc2c`
- `research/func_800C16A0_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800C16A0.py` SHA-256: `21e3f627b1822214fc1af9f5f2c6eb601c08b1e88f0b7d96abbf7cc80db83583`
- `tools/build_original.py` SHA-256: `14acc425a82b35d72ac912f3e44592c61ab9f6a9c603435642fa64fb8b00070a`
- `tools/build_full_game_inventory.py` SHA-256: `532519acd52531169668e967cd9930af064f69260df9bc86ce24ed0af4ec325e`
- `build/research/func-800c16a0-verification.json` SHA-256: `33e743fe2a00ca456e4c123f33c18bb3bf1af5e978a9e587119c955ec70b1662`
- `build/original-build/original_recovered_all.o` SHA-256: `cc70c87b0997dc2b2f6069bc1a331b98581a3e914bfb2a06795402ef0c608b60`
- `build/original-build/original_build_manifest.json` SHA-256: `eeb3ec6a5dfbe4f60b0f4ce4617335f23e27126c9d229d41618e8227c6ce12c0`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `1b0b2a02e07dbfc871de9ab5caaef3099858c7978c1b97412240ef4c30c85906`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `ae316771f57fd736228ceb252bc324d01bc7db1c94aa2229e3c7ba6c8ea26608`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `84aec75771055fcc4e21489de55f5bf64b08a62800cddffb433b141c0878c51f`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
