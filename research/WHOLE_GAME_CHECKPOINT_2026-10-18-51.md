# Whole-game decompilation checkpoint — 2026-10-18 target paths and evidence refresh

## Player combat paths

Recovered four readable `func_8004AFAC` path candidates in `research/player_combat_paths.cpp`: the null-target early return (256 cases), target-state latch/timer decay at `0x8004B018-0x8004B138` (512), environment target eligibility at `0x8004B138-0x8004B19C` (768), and match/player-state target latch at `0x8004B19C-0x8004B208` (1,024). The three normal-path slices are contiguous from `0x8004B018` through `0x8004B208`. The reports together pass 2,560 pristine-DOL path comparisons, check relevant memory state and boundary cases, and are DOL/source/verifier/linker/ELF hash-bound. These remain path-level claims only; `func_8004AFAC` itself is still an assembly fallback and receives no function or byte credit.

## Report freshness repair

The strict inventory check found three old `APP_Process` stage-5 path reports whose generated `source_sha256` field pointed at `verify_app_process_state5_stage4.py` instead of each report's own verifier. Corrected the stage-5, stage-6 and stage-9 verifier scripts, reran each (18 cases each), and regenerated the inventory. Current state: 36/36 path-level entries are hash-current and verified. This freshness gate now checks original DOL SHA-1 and each report's candidate source, verifier, linker and compiled ELF hashes.

## Build and whole-game status

`tools/build_original.py` succeeds with 112 source modules, including the candidate path module, as a relocatable bundle; this is not a matching DOL. The DOL remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Inventory: 2,379 routines; 1,351 verified; 267,240 verified code bytes total, including 246,824 game-specific bytes (31.99% of the 771,668-byte game-specific denominator); 671 assembly fallbacks / 491,020 bytes; 355 SDK/runtime routines / 172,972 bytes. No boot/play validation was performed. Full readable recovery and matching-DOL work remain unfinished.

## Baseline diff

`BASELINE_MANIFEST.json` and `baserom.dol` were not edited. Relevant added/updated files for these increments: `research/player_combat_paths.cpp`, `tools/verify_player_combat_state_init.py`, `tools/verify_player_combat_environment_target.py`, `tools/verify_player_combat_match_target.py`, `tools/build_full_game_inventory.py`, and `tools/verify_app_process_state5_stage5.py`, `tools/verify_app_process_state5_stage6.py`, `tools/verify_app_process_state5_stage9.py`. Fresh verification JSON reports are under `build/research/`; inventory/reconciliation outputs are `research/FULL_GAME_PROGRESS.json/.md` and `research/MERGED_DECOMP_PROGRESS.json/.md`. The earlier checkpoint lists the linker script and original-build inclusion for the combat-path module.

SHA-256 for verifier freshness repair and rebuilt inventory evidence:

- `tools/verify_app_process_state5_stage5.py`: `f7a981f63bfe87638a7d742b1f2b74d7a6ecf3b00530472a0cbf96b22241f8d8`
- `tools/verify_app_process_state5_stage6.py`: `81a69f86cf2eef2121268dc3377430ccc114baa51d657fc370616de1566609ae`
- `tools/verify_app_process_state5_stage9.py`: `809dad73e1e9616b0491c4a797a5bcd4c15b03db7f516e75fc1759b8dc4af2e1`
- `research/FULL_GAME_PROGRESS.json`: `7a57d9a12e06d13566625af1975ad814c8e240e0f6cac440c82cca2d5d391fd2`

## Next work

Continue `func_8004AFAC` from `0x8004B208` through collision target selection and output position calculation. Keep the full executable scope active and refresh hash-bound evidence and the original-source bundle after each substantive recovery.
