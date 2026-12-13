# Whole-game decompilation checkpoint — CEnvironment object status paths

## Recovery increment

Added three bounded readable C++ candidates in `research/environment_process_paths.cpp` for `func_80031FBC` (`0x80031FBC`), its 50-entry object loop:

- `Func80031FBCInactiveAndState1Path` covers slots in state 0 or 1. State 1 increments its byte counter by five, clamps a wrapped result above `0x7E` to `0x7F`, and changes the state to 3. The full pristine-DOL verifier passes 2,312 cases.
- `Func80031FBCState2CounterPath` covers one state-2 slot and 49 inactive slots. It increments the byte counter when its result is not `0x14` or `0x46`. The two threshold branches are excluded. The verifier passes 1,618 cases, including exhaustive counter values (except preincrement values `0x13` and `0x45`) at slots 0, 24 and 49.
- `Func80031FBCState3TimedTransitionPath` covers one state-3/subtype-1 slot and 49 inactive slots. It advances the timer, adds the global float step, calculates the wrapped `15 * interval` threshold, and transitions the slot to state 9 at the threshold. The verifier passes 1,018 cases spanning every slot, boundary timers, multiple intervals and deterministic randomized fixtures.

All three verifiers compare the full `0x60000`-byte environment buffer, `r14-r31`, stack pointer, and—on the floating-point state-3 path—`f25-f31`, against full pristine-DOL routine execution. Other object states and state-2 threshold effects remain uncovered, so `func_80031FBC` remains assembly-backed. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Build and inventory

The candidates are included in the original-source relocatable bundle. Build succeeds with 120 source modules and 121 artifacts; `original_recovered_all.o` SHA-256 is `696a9e09ccb6b1fcd37f50c90287a2562a02403c4954c20604564f9ba3e58ba1`. This bundle is not a matching DOL. Inventory records all three as path-level evidence with zero routine/byte credit. Coverage remains 1,365/2,381 routines and 270,452/771,668 game-specific code bytes (32.4020%); 661 assembly fallbacks total 489,668 bytes and 355 SDK/runtime routines total 172,972 bytes. Inventory generation and 13-input reconciliation pass. No boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/environment_process_paths.cpp` — SHA-256 `46edfd857aef5b58b8bbd35677a613993b0effbdf8cfa9fc42f215439da9590e`
- `research/environment_process_paths.ld` — SHA-256 `f0409223e37a3b1a5df0a7690ce86ff18dd57c6791d00cb94c6f440f3e9b697e`
- `tools/verify_environment_process_paths.py` — SHA-256 `da1f99c2f97b9e643fe0aa408fbce001b86d22cfb1231b3c050a5ea8ae7555a5`
- `tools/verify_environment_state2_counter_path.py` — SHA-256 `022fff3290f6c0ee82f98e44d7a17e54ec20d3f9e1294c805ba9d9dc877fc7ce`
- `tools/verify_environment_state3_timed_transition_path.py` — SHA-256 `473722c61fabbbbeaf04bfc23e31d1adaa05d9c8c91625b130e3c9f39ea8eb80`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- Three hash-bound reports under `build/research/environment-*-path-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next

1. Trace the remaining state-3 subtypes and state-2 threshold effects in `func_80031FBC`; preserve service call order and object/global dependencies.
2. Expand environment fixtures from actual initialization/caller state; continue collision/movement callers and object collision/destruction.
3. Continue the whole-game backlog across player/combat, battle lifecycle, arena events, frontend, audio/runtime and executable layout. Keep readable-source recovery and matching-build work separate.

The whole-game assignment remains in progress.
