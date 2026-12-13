# Whole-Game Decompilation Checkpoint 209 — 2026-10-19

## Completed

Recovered `func_800B1038` (108 bytes), which dispatches the cleanup routine for each populated renderer record, then resets the registry count. The per-record callee at `0x800B8B68` remains separate and is intercepted at the same call boundary in both executions.

Differential verification passed 129 contexts spanning empty, positive and signed-negative counts plus pointer variations. It compared render-list call order and arguments, count reset, callee-saved GPRs and stack; 1707 dispatched records were exercised.

The original-source relocatable build succeeded, inventory integration recognized the function, and the 13-input progress reconciliation passed.

## Whole-game inventory

- Catalogued routines: 2384
- Complete verified routines: 1426 (278,148 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 257,732 / 771,668 bytes (33.3993%)
- Assembly fallback: 603 routines / 481,972 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/renderer_registry_candidates.cpp`: `19af4f8a0667a48f1f62b471b30577a30d313142307a5166b98e976f299ab037`
- `research/renderer_registry_candidates.ld`: `12a363d15cafec20d79e2c11806fece7e31be32e708b5b118762154e2a940014`
- `tools/verify_renderer_registry_candidates.py`: `7255f500a10d0a0dc09307a61afda95fdb1f74aa4f9a38e6b94b3151247fc2f3`
- `tools/build_original.py`: `9bab7a7b225e0d8bbf167fce9258c379985aef96fedc810cddedc1e59a95e564`
- `tools/build_full_game_inventory.py`: `14752464081b312ed87e534b6929dc3dc7dcea363c3d06634812d6a1cb2a6111`
- `build/research/renderer-registry-candidates-verification.json`: `afe51477b647982d9b4a96a297f8df7dd02b614a465816aebaa1001cca74e2a3`
- `build/original-build/original_build_manifest.json`: `d9bcd0152e58d338a1300c6eb6db78b895d9305c41155e140982eef6b28c5e14`
- `research/FULL_GAME_PROGRESS.json`: `9d5f98babe5052308633c53e9b490bed037a1dbde5fabc6084a40a87bb87b8f2`
- `research/FULL_GAME_PROGRESS.md`: `5e00f4da07104603033390b66c5ad537c488fb327dc750764a38b320e384e2e1`
- `research/MERGED_DECOMP_PROGRESS.json`: `e9505f04fe73fb49e2b4b2fa5e84a9d714c3d54254663b6983cf86799476b975`
- `research/MERGED_DECOMP_PROGRESS.md`: `f1f8252d4e58eed3f931d99a42a984c50ce8b76182f30368794d943cf19e00fc`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue broad whole-game recovery, especially combat reaction/damage/event flow, remaining scene and render routines, collision/movement callers, engine, arenas, frontend, audio and build/layout work. The `DoesAttackConnect` parent remains assembly-backed.
