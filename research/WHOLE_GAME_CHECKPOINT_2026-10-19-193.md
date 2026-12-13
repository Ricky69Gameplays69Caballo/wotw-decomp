# Whole-Game Decompilation Checkpoint 193 — 2026-10-19

## Completed

Recovered and integrated `func_800C951C` (88 bytes), a front-end configuration helper wrapper. It clears the shared error word at `0x80259F48`, calls the verified `func_800C78A8(argument, configuration)`, and propagates its result. That helper stores `0x2000` at configuration offset `+4` and returns zero. Differential verification passed 256 combinations of output pointer, argument, prior error value and configuration bytes; the full configuration area, reset global, unchanged output word, return value, stack, SDA and callee-saved GPRs matched. Original-source relocatable build, inventory and 13-input reconciliation succeeded. The whole DOL remains unmatched.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1409
- Verified code: 275948 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 255532/771668 bytes (33.1142%)
- Assembly fallback: 617 routines / 484172 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800C951C_candidates.cpp` SHA-256: `ee7eee10c465b4d0a7e3208a6f138d1c9ac6ef62e4a4013d34115939ae770c34`
- `research/func_800C951C_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800C951C.py` SHA-256: `2b507dbe686f2eaf66e14dcf729b811a737135691cb87e6a0063455545fdc9e1`
- `tools/build_original.py` SHA-256: `cf9cb7d1ad0e3630150355b6bbbf2e41d8f203c84975a6fc152cadd983da7c7f`
- `tools/build_full_game_inventory.py` SHA-256: `a7c3053a5f1f67a98bc840fc61616bcea5bb4cf247d69817c5a48068b87b08f4`
- `build/research/func-800c951c-verification.json` SHA-256: `9c620c9d77617d83ace9578c94a06ac6fe2ec27999d0203a9c2864bbdd006699`
- `build/original-build/original_recovered_all.o` SHA-256: `1760cc988c9aac519ccb2e4545e8731ce441073e44eaf21a43e1d1d19ef485ea`
- `build/original-build/original_build_manifest.json` SHA-256: `a6589441e151c8b704df82ff4c19820debe1dfc502de6a72516a88c3b6c6f8da`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `bda022fc3b0edde13dcc9719004c75e3db290b39c8c2baaac613682ee0c47dce`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `d9d7e66c23a1d3589e57cbe34a4a965e0dea71516269f7ca8220363ba2e7f067`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `006f815fda375c103ab0061a0244ca603565408fbd5b8eaad2d6ada486599e18`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
