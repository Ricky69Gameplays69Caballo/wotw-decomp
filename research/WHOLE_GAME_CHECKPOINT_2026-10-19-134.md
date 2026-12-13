# Whole-game decompilation checkpoint — CEnvironment object state paths

## Recovered and verified paths

Added five bounded readable C++ candidates in `research/environment_process_paths.cpp` for the 50-object loop in `func_80031FBC` (`0x80031FBC`):

- Inactive/state-1 processing — 2,312 pristine-DOL cases.
- State-2 counter update away from postincrement thresholds `0x14` and `0x46` — 1,618 cases.
- State-2 `0x46` transition to state 3 for arenas outside 0, 1, and 8 — 431 cases.
- State-3/subtype-1 timer, float increment, wrapped `15 * interval` threshold and transition to state 9 — 1,018 cases.
- State-3/subtype-0 bomb classification and timer initialization — 1,586 cases across all arena byte values and relevant object subtypes. This path calls the separately reconstructed and verified `IsObjectABomb__12CEnvironmentP6OBJECT` at `0x80031F18`.

The path verifiers execute the complete original routine from the pristine DOL and compare the full `0x60000`-byte environment fixture, `r14-r31`, and stack pointer. The floating-point state-3 path also checks `f25-f31`. The state-2 threshold-`0x14` effect and arena-specific branches for threshold `0x46`, other state-3 subtypes, and remaining object states are still incomplete; `func_80031FBC` remains assembly-backed. No whole-function credit is claimed. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Build and inventory

The candidates are included as source modules in the original-source relocatable build. Build passes with 120 source modules and 121 artifacts; `original_recovered_all.o` SHA-256 is `f64c69a8a4c3ce9139ed35ec3397beb0f82e1cf8ad2779d472771987b8f0962f`. This is not a matching DOL. The refreshed inventory marks the candidates as path-level evidence with zero routine/byte credit; coverage remains 1,365/2,381 functions and 270,452/771,668 game-specific bytes (32.4020%), with 661 assembly fallbacks/489,668 bytes and 355 SDK/runtime functions/172,972 bytes. Inventory generation and 13-input reconciliation pass. No boot/play validation was performed.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/environment_process_paths.cpp` — SHA-256 `b9915f3af84cfa611b338b3606da30c1b5e7e7d7cf9343c26020db15516e48b7`
- `research/environment_process_paths.ld` — SHA-256 `f0409223e37a3b1a5df0a7690ce86ff18dd57c6791d00cb94c6f440f3e9b697e`
- `tools/verify_environment_process_paths.py` — SHA-256 `da1f99c2f97b9e643fe0aa408fbce001b86d22cfb1231b3c050a5ea8ae7555a5`
- `tools/verify_environment_state2_counter_path.py` — SHA-256 `022fff3290f6c0ee82f98e44d7a17e54ec20d3f9e1294c805ba9d9dc877fc7ce`
- `tools/verify_environment_state2_threshold70_path.py` — SHA-256 `1e3ab1ddfa5c306001ae4a890aba6fdfca13697d892c61853fff2d2c3c8ad35f`
- `tools/verify_environment_state3_timed_transition_path.py` — SHA-256 `473722c61fabbbbeaf04bfc23e31d1adaa05d9c8c91625b130e3c9f39ea8eb80`
- `tools/verify_environment_state3_bomb_case_path.py` — SHA-256 `e2f3578fb09c57ee37da78b94a7758017ab3c01fc62869a8fd15d78af2db4935`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- Five passing hash-bound reports in `build/research/environment-*-path-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

1. Recover state-2 threshold `0x14`, including `CreateEffect` argument selection, then the special arena effect branches at threshold `0x46`.
2. Continue state-3 subtype 2's object scan and remaining state branches in `func_80031FBC`.
3. Expand environment caller/initializer fixtures and proceed across collision/movement, player/combat, battle lifecycle, arena events, frontend, audio/runtime and executable layout.

The whole-game goal remains active and incomplete.
