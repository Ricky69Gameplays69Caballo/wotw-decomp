# Whole-game decompilation checkpoint — player combat counter initialization

## Recovery increment

Added `Func8004AFACInitializeStoredCounterPath` to `research/player_combat_paths.cpp` for the conversion and store at `0x8004BD78-0x8004BDA0`. The source byte at `instance+0x2EE` is interpreted as signed; the resulting halfword at `instance+0x18` is `(100 - signed_byte) / 5`, using truncation toward zero. `tools/verify_player_combat_stored_counter_init.py` passes 384 pristine-DOL comparisons: every possible source byte plus 128 randomized repeats. Full instance bytes and the boundary route match.

The stored-index route from `0x8004BD20` remains verified in 256 cases, and the cooldown reset/threshold-roll segment remains verified in 4,608 cases. All 26 `verify_player_combat_*.py` reports pass at the current source hash. These are path-only increments and add no routine or byte credit.

The original-source relocatable build succeeds with 116 modules. Inventory: 2,381 functions; 1,364 reconstructed and verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); 355 SDK/runtime functions. Reconciliation checks 13 inputs. This is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue from `0x8004BDA0` through the counter-zero branch, target helper, and subsequent timer/index handling. Continue broad recovery across combat, movement, battle lifecycle, frontend, arena systems, audio/runtime, bootstrap, and executable layout.
