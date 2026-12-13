# Whole-Game Decompilation Checkpoint 217 — 2026-10-19

## Completed

Recovered and integrated `func_800BCF18` (72 bytes), which checks the renderer magic value `0x12345678`; on mismatch it reports the guard format string and calls `PPCHalt`. Differential verification passed 128 pristine-DOL cases, covering the valid sentinel, invalid values and randomized words. `OSReport` and `PPCHalt` were intercepted identically in both runs; call order/format argument, return register, global sentinel, saved GPRs and stack were compared.

Checkpoint 216's `func_800BCD94` (388 bytes) is also integrated. It partitions 8-byte render records by the float at offset 4, swaps the final pivot into place and returns the partition index. Differential verification passed 1,072 pristine-DOL cases including singleton, ordered/reversed subranges, duplicate values, infinities and signed zero, comparing return value, array bytes, cursor/temp globals and ABI state. A NaN-containing fixture did not terminate in the DOL instruction budget, so NaN values were excluded from passing partition evidence.

The original-source build succeeded with both routines included; inventory refresh and 13-input reconciliation passed. Checkpoint 217 adds these 460 bytes over checkpoint 216.

## Whole-game inventory

- Catalogued routines: 2,384
- Complete verified routines: 1432 (280152 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 259736 / 771,668 bytes (33.6590%)
- Assembly fallback: 597 routines / 479968 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/renderer_partition_candidates.cpp`: `64c26f355e475b25756d3706234a4373c9641eb2ac90e3675caf88c128def1af`
- `research/renderer_partition_candidates.ld`: `acb58a8d85999dd6e330ddc5bf1c442ba90cfc1b1c84899b19cc512237629eeb`
- `tools/verify_renderer_partition.py`: `c12683807884dabf0cd74a5ca47e4b3183effe45afe9522a5c3b0f569549251c`
- `research/renderer_magic_guard_candidates.cpp`: `651c783feccf9fb0cc247add8b0cd2faa94ad1f9ae7c018e359f6a8c65be5a16`
- `research/renderer_magic_guard_candidates.ld`: `d87ed0d11c025d234f80ca454fadefc7ffe1e7cdcaa1a1e9857d277bcb670f88`
- `tools/verify_renderer_magic_guard.py`: `ab18c305ee1275595d4a28c68b73125d66815d68b4f10dc8815132a5c9e936cc`
- `tools/build_original.py`: `d9c68e087071004df21173a1f2132521f4cc5b48a9e3402d6be4484e99174cde`
- `tools/build_full_game_inventory.py`: `99601aadc62e22e23aed09916427a25f2cba4401d758e449ae8f5260854ccca1`
- `build/research/renderer-partition-verification.json`: `5cf744f8b2acdc34c06a4cb6adb7b574cee3d4faccabf9b28d5f6bffb3270e84`
- `build/research/renderer-magic-guard-verification.json`: `1eda70779bc673278accea405226870a5c9e78365897b60d8c9de0f27ba795f6`
- `build/original-build/original_build_manifest.json`: `73149482145b7e5c0e3d496840446e54999e62903f9a9087d2ce946f119d0c36`
- `research/FULL_GAME_PROGRESS.json`: `da2c580175efe2401318ffc44a0a6275c9b783002ea0e65500563e5dde775dbd`
- `research/FULL_GAME_PROGRESS.md`: `7ea65a2842da8c7c2de761e0cef83db99f2a1d41edd32152861b78005603599b`
- `research/MERGED_DECOMP_PROGRESS.json`: `031f756428e0407db9cd769cf6f2913b0c821e6ed797dde004ac2b141ff94382`
- `research/MERGED_DECOMP_PROGRESS.md`: `5675b1f200cbb326b05a0c9962c0bcb3030096670f9dc9858f9a9db43914be48`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Compose the now-readable transform helper, clip predicate and render-list routine end to end against the pristine DOL, then continue adjacent renderer recovery and broader game subsystems. Full-game decompilation and original matching/layout work remain active.
