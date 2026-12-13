# Whole-game decompilation checkpoint — player combat counter zero gate

## Recovery increment

Added `Func8004AFACStoredCounterZeroGatePath` to `research/player_combat_paths.cpp` for `0x8004BDA0-0x8004BDAC`. A zero halfword at `instance+0x18` continues to target handling at `0x8004BDAC`; any nonzero signed halfword routes to `0x8004C418`. The verifier exhaustively compares all 65,536 signed halfword inputs against pristine-DOL execution. It also confirms no counter mutation at signed extrema and representative values around zero.

The prior counter conversion is verified for all byte values plus randomized repeats (384 total). The stored-index branch is verified in 256 cases, and cooldown reset/threshold roll in 4,608 cases. All 27 player/combat path verifiers pass against current source hashes. These remain path-level increments without routine or byte credit.

The original-source relocatable build succeeds with 116 modules. Inventory: 2,381 functions; 1,364 reconstructed and verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); 355 SDK/runtime functions. Reconciliation checks 13 inputs. The bundle is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue from `0x8004BDAC` through the target-helper call and subsequent timer/index handling, then continue whole-game recovery across combat, movement, battle lifecycle, frontend, arena, audio/runtime, bootstrap, and executable layout.
