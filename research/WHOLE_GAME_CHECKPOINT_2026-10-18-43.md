# Whole-game decompilation checkpoint — 2026-10-18 CPlayerAnim input filters

## Input-filter recovery

Added `FilterInvalidInputsModeAndTimerPath` to `research/player_input_candidates.cpp`, translating DOL `0x800383BC` through `0x800385B0` (500 bytes). The segment handles event-mode and animation-state masks, owner-state gates, the state-12 flag update, timer expiry, FPS-dependent cooldown lengths, and returned input words. It has no external calls.

`tools/verify_player_input_mode_timer_path.py` passes 4,096 pristine-DOL comparisons. Cases cover every animation-state byte, targeted edge masks, deterministic random 64-bit input pairs, four frame-rate values, owner mode/state, event flag, invulnerability, timer and cooldown combinations. It compares the returned high/low words and the relevant `CPlayerAnim` state bytes. The preceding segment `0x80038258` through `0x8003831C` was rerun after the shared candidate source changed and still passes 4,096 cases.

Both path reports are hash-bound to the DOL, shared candidate source, linker script, verifier and compiled ELF. They appear in the whole-game progress report as `verified_path_segment`; neither adds function-count or byte-coverage credit. The intervening block `0x8003831C` through `0x800383BC` remains assembly and contains `ObjectInRange` and `CreateEffect` paths, so the 2,996-byte parent function is not recovered yet.

## Build and inventory

The original-source relocatable build succeeds with 111 source modules. The manifest reports `manifest_current: true`, output `build/original-build/original_recovered_all.o`, and `matching_dol: false`. Inventory and reconciliation both succeed. Current whole-function inventory is unchanged: 2,379 routines; 1,350 verified / 264,244 total code bytes, including 243,828 game-specific bytes (31.60% of the 771,668-byte game-specific denominator); two unverified whole-function candidates / 1,860 bytes; 672 assembly fallbacks / 494,016 bytes; and 355 SDK/runtime routines / 172,972 bytes. The new 696 bytes of path-level recovery are reported separately with zero function and byte credit.

The original DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. `BASELINE_MANIFEST.json` SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`. Configured compiler versions are Zig 0.15.2 and AMD LLD 23.0.0.

## Evidence hashes

- DOL SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Candidate source SHA-256: `695e4c8143ec5c6260994fead99795e7d1d9edd9cac0f9b5e20f6414c288f6ca`
- Linker script SHA-256: `052253d1c637c14a826e439556fe1f1440bf48b8cd5f73318c18fa0aa7e43f50`
- Prefix verifier SHA-256: `d827edc3711271361d0710c568345d544c84b0e1e5e6c666c6a5bac25500ec12`
- Mode/timer verifier SHA-256: `65d3122cec623c2da3c878368251996fa34ede34aa83b233aa6a34f6fc716bb2`
- Prefix report SHA-256: `ab950e110670ea049f651a7b6eacc843252e4fad4c892c0f2d3a043f94c284d5`
- Mode/timer report SHA-256: `2560c7d49ee5dd3eb63d37a2c540965013962fcd580ce044fe748512f633a086`
- Candidate ELF SHA-256: `09ad21d9790db9e1e94e9c2efda7ca8d31b04d429f4cbc05f2781ec57a7ded6f`
- Integrated source bundle SHA-256: `4c25b28d6d69bcd689df7b929ebe390796142295d432413b3a9646eccec8ee5f`
- Build manifest SHA-256: `3d1d63516fe8d451524941cc8c6c521016da323b0b45d9df8017a7c4772fbbad`
- Full progress JSON SHA-256: `bfe11df86e0979aecf399bdc806463302a7c8077887e35695a2e06e95cbf6acf`
- Reconciled progress JSON SHA-256: `aab1f7a13cf788ce180a31aeb077092ffac3e27930abb84c48c9c38d0cca8cef`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed files in this increment

`research/player_input_candidates.cpp`, `tools/verify_player_input_mode_timer_path.py`, `tools/build_full_game_inventory.py`, `build/research/player-input-path-verification.json`, `build/research/player-input-mode-timer-verification.json`, `build/research/player_input_candidates.o`, `build/research/player_input_candidates.elf`, `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`, `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. The prefix verifier/report were refreshed because they share the candidate source. No original assets were modified. The repository has no Git metadata; the baseline manifest remains unchanged.

## Next work

Continue into the uncovered `0x8003831C`–`0x800383BC` environment/effect segment of `FilterInvalidInputs`. Establish exact `ObjectInRange` and `CreateEffect` arguments and side effects with real DOL calls or explicitly logged doubles, then differentially test that path. Continue the remaining player-input filters and broaden recovery across movement/combat, battle lifecycle, frontend/audio/runtime, and original build/data matching. Whole-game recovery remains unfinished.
