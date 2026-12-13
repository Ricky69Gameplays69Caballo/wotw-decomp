# Whole-game decompilation checkpoint — CEnvironment object state paths

## Recovery increment

Added four bounded readable C++ candidates in `research/environment_process_paths.cpp` for `func_80031FBC` (`0x80031FBC`), its 50-entry object loop:

- `Func80031FBCInactiveAndState1Path`: state-0/state-1 records; 2,312 pristine-DOL cases.
- `Func80031FBCState2CounterPath`: one state-2 record away from its `0x14` and `0x46` postincrement thresholds plus 49 inactive records; 1,618 cases.
- `Func80031FBCState3TimedTransitionPath`: one state-3/subtype-1 record plus 49 inactive records; timer, float update, wrapped `15 * interval` threshold, state-9 transition; 1,018 cases.
- `Func80031FBCState3BombCasePath`: one state-3/subtype-0 record plus 49 inactive records; arena/object classification and timer initialization; 1,586 cases across every arena byte and the relevant object subtype IDs. It calls the original `IsObjectABomb__12CEnvironmentP6OBJECT` at `0x80031F18`, whose C++ reconstruction has separate player-suite verification.

The verifiers compare the full `0x60000`-byte environment fixture, `r14-r31`, and stack pointer; the state-3 timed path also checks preserved `f25-f31`. Each runs the full original routine from the pristine DOL. The state-2 threshold effects and remaining state/subtype branches are still not reconstructed; `func_80031FBC` remains assembly-backed. Target DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Build and inventory

The candidates are included in the original-source relocatable bundle. Build succeeds with 120 source modules and 121 artifacts; `original_recovered_all.o` SHA-256 is `c7943f915f69c70217accb544ce80ded944cba61158f0e913a01b5f0d9344b2f`. This is not a matching DOL. Inventory records all four as path-level evidence with zero routine/byte credit. Coverage remains 1,365/2,381 routines and 270,452/771,668 game-specific code bytes (32.4020%); 661 assembly fallbacks total 489,668 bytes and 355 SDK/runtime routines total 172,972 bytes. Inventory refresh and 13-input reconciliation pass. No boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/environment_process_paths.cpp` — SHA-256 `0080b316bd3c29ae30b09aaecf98a0ae3a24274b2078ba918b46e30067f4a022`
- `research/environment_process_paths.ld` — SHA-256 `f0409223e37a3b1a5df0a7690ce86ff18dd57c6791d00cb94c6f440f3e9b697e`
- `tools/verify_environment_process_paths.py` — SHA-256 `da1f99c2f97b9e643fe0aa408fbce001b86d22cfb1231b3c050a5ea8ae7555a5`
- `tools/verify_environment_state2_counter_path.py` — SHA-256 `022fff3290f6c0ee82f98e44d7a17e54ec20d3f9e1294c805ba9d9dc877fc7ce`
- `tools/verify_environment_state3_timed_transition_path.py` — SHA-256 `473722c61fabbbbeaf04bfc23e31d1adaa05d9c8c91625b130e3c9f39ea8eb80`
- `tools/verify_environment_state3_bomb_case_path.py` — SHA-256 `e2f3578fb09c57ee37da78b94a7758017ab3c01fc62869a8fd15d78af2db4935`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- Four passing reports in `build/research/environment-*-path-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next

1. Recover state-2 threshold behavior: the `0x14` effect dispatch and `0x46` transition, preserving arena-specific calls and the timer/state fields.
2. Trace state-3 subtype 2's object scan, identify fixtures and external service dependencies, then continue remaining object states.
3. Expand environment paths from actual caller initialization and collision/movement interactions; continue the broader player/combat, lifecycle, arena, frontend, audio/runtime and executable-layout backlog.

The whole-game decompilation remains in progress.
