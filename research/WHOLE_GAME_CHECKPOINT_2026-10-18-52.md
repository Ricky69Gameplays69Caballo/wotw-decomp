# Whole-game decompilation checkpoint — 2026-10-18 target-path continuation

## Work completed

Continued the original GTJE5L Rev 0 recovery in `research/player_combat_paths.cpp`. Added and differentially verified two readable path candidates in `func_8004AFAC`: owner-state classification (`0x8004B208-0x8004B238`, 512 cases) and scan timer/random environment selection (`0x8004B238-0x8004B2A8`, 512 cases). Together with the four earlier null-target, state/timer, environment-eligibility, and match/player-latch paths, all six verifiers pass 3,584 pristine-DOL comparisons. These are path-level claims; `func_8004AFAC` remains an assembly fallback and receives no function/byte credit.

An attempted dispatch candidate beginning at `0x8004B2A8` did not pass: the original path raised an unmapped low-memory read in the differential harness. That candidate was removed and is not credited. Continue tracing that branch with correct low-memory/global setup before claiming recovery.

## Build and inventory

`tools/build_original.py` succeeds as a 112-module relocatable original-source bundle. It is not a matching DOL. Refreshed inventory: 2,379 routines; 1,351 verified; 267,240 total verified code bytes, including 246,824 game-specific bytes (31.99% of the 771,668-byte game-specific denominator); 671 assembly fallbacks (491,020 bytes); 355 SDK/runtime routines (172,972 bytes). Reconciliation checks 13 inputs successfully. The duplicate owner-state path row in the inventory spec was removed; no routine or byte totals changed. No boot/play validation was run.

DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. `BASELINE_MANIFEST.json` and `baserom.dol` were not edited. Whole-game readable recovery and matching-DOL build remain incomplete.

## Next

Resume `func_8004AFAC` at `0x8004B2A8`, establish the low-memory alias/global and virtual-call behavior in the DOL harness, then recover and verify the target-data dispatch and subsequent target selection/output-position paths. Continue the whole executable across other subsystems rather than treating this function as the overall endpoint.

## Current source and report hashes

- `research/player_combat_paths.cpp`: `8e3917b95bbb25444dc8e1d28d24163114213c2d20fc09f3edb3823cd58248c5`
- `research/player_combat_paths.ld`: `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`
- `tools/verify_player_combat_paths.py`: `82dc3c598d8a8349497ff40c606ba5edc05b58a63b0b2f9f68460ba9099b155c`
- `tools/verify_player_combat_state_init.py`: `f8af0120cc476694f27f7b360608464973af304b9ba9b45bb1a43374d7e9a2a7`
- `tools/verify_player_combat_environment_target.py`: `bba535e8e20ff7b2527730eeb674222fbd1861f69753b43563538278c1179491`
- `tools/verify_player_combat_match_target.py`: `011129378ee65a9cabe00b6baa135e31c1ed9ea09da1f73c718c13c8b8e1d044`
- `tools/verify_player_combat_owner_state_flag.py`: `43eb0aea9a14ab886f99f7e94fe1ee22b834c9d3bd07bcee6eeb80820c72dd4a`
- `tools/verify_player_combat_scan_rng.py`: `586c6d8658d67b2a0e8f50462bed23279ad109fc444ec8725e8e235c969bb01d`
- `tools/build_full_game_inventory.py`: `205e64227bf14058361820160e34bd3f197ead78c11abe760ba498c32cbc52e9`
- `research/FULL_GAME_PROGRESS.json`: `83861563f4394185baca07bf3ba8555065608d2e95a37c1e3e2c473f9089e153`
- `research/MERGED_DECOMP_PROGRESS.json`: `90266188279e6e6121faaf3d8b3541f8e1d4e9a4048778feb0eb9902c854d92e`
