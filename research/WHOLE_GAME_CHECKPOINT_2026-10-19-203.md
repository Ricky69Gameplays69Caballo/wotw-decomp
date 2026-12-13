# Whole-Game Decompilation Checkpoint 203 — 2026-10-19

## Completed

Recovered the complete 268-byte audio cue initializer `func_800C1734` at `0x800C1734` as readable C++. It reads the selected cue record, creates two DSP voices from the record's channel headers, applies each channel's start sample and playback parameters, stores both voice pointers, and marks the audio system initialized. The candidate is integrated into the original-source relocatable build and classified under audio presentation.

Differential verification passed 128 pristine-DOL whole-function comparisons using cue indices across 0–255 and randomized cue-record bytes and allocator limits. It checks allocator arguments, the full audio state block, both voice objects, unchanged cue bytes, stack/SDA and callee-saved registers. The OS-backed allocator at `0x800C1A10` was intercepted consistently in original and candidate execution; voice parameter and configuration helpers `0x800C4B64` and `0x800C5A54` executed from the original DOL. This verifies the routine under controlled allocation behavior; it does not establish full hardware audio behavior or a matching DOL.

The original-source build succeeded, inventory refreshed, and 13-input reconciliation passed.

## Whole-game inventory

- Catalogued routines: 2,381
- Complete verified routines: 1,413 (276,440 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 256,024 / 771,668 bytes (33.1780%)
- Assembly fallback: 613 routines / 483,680 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original-source modules: 156
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest unchanged: SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Evidence hashes

- `research/func_800C1734_candidates.cpp`: `95604e236ebc8a75a7de7adb072095efc8aa13155eb4de1add7f4f37bb7163ec`
- `research/func_800C1734_candidate.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `tools/verify_func_800C1734.py`: `222ebb9c49c3482296562b8440de0baa54ef69c24bfc60e24713dfd23abbb4fb`
- `tools/build_original.py`: `385bf92bf7a9c3ae29dcfd9124a7855fe1a5273905f1a46df7cfa81faf5e9bd4`
- `tools/build_full_game_inventory.py`: `6fae2fe0826358d6fdc1dfab256c08bf38e8798774524b54c2bc8b8c9f0a5796`
- `research/GAME_AUDIO.md`: `14f1a00dac1d4d260cbf71b018863897bae3193e5bcb6394c7028f3af839ba6a`
- `build/research/func-800c1734-verification.json`: `de51198d5af52accb447a0231c2eb3f4a7261ad2d3a823c20c50883172585d28`
- `build/research/func_800C1734_candidate_verified.elf`: `d4e33c5a5fb76464084367e9ad1db7693d24b5704dd5e872881e03185b17590e`
- `build/original-build/original_build_manifest.json`: `3efccf5471049a8d534a913c6bc7b09bd17e5302d9bd1d2aa35a1c412bdcdfc9`
- `research/FULL_GAME_PROGRESS.json`: `e8cb9124b63fa1c046a2a405d8658dcb551b4b26f6ac9c82b8c799dcffeefe47`
- `research/FULL_GAME_PROGRESS.md`: `4a430f8099cf7e82be5d164afe127915140154cc956c71334564829f64bdb070`
- `research/MERGED_DECOMP_PROGRESS.md`: `b41f1524c16053d76019b23bb411a1b274adb592b71bbe2971f1ef0df0974157`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Continue original audio and runtime recovery where dependencies are now mapped, while returning to the open `DoesAttackConnect` reaction, damage, and event branches. Keep progress broad across engine, gameplay, frontend, arenas, rendering, and data/build layout. The full DOL remains nonmatching; the whole-game objective remains active.
