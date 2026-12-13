# Whole-game decompilation checkpoint — player combat target-helper call setup

## Recovery increment

Added `Func8004AFACPrepareD7F4DispatchPath` to `research/player_combat_paths.cpp` for `func_8004AFAC` from `0x8004BDAC` through the internal continuation block at `0x8004C2CC`. The code sets `r3` from `r31`, `r9` from `r28`, and `r10` from `r29 | 1`; the other live argument registers are preserved. The candidate returns the full `r3-r10` tuple for verification. `tools/verify_player_combat_prepare_d7f4_dispatch.py` compares 1,025 randomized/live-register fixtures against pristine DOL execution at the continuation entry. That continuation calls the separately reconstructed `func_8004D7F4`; the call and its effects are outside this path.

The adjacent stored-counter zero gate is exhaustively verified for all 65,536 signed halfword values. The percentage-to-counter conversion covers all 256 byte values plus randomized repeats. All 28 combat path verifiers pass at current source hashes. These path segments do not add whole-function or byte credit.

The original-source relocatable build succeeds with 116 modules. Inventory: 2,381 functions; 1,364 reconstructed and verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); 355 SDK/runtime functions. Reconciliation checks 13 inputs. Not a matching DOL and not boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Recover the helper at `0x8004C2CC` and then trace the post-call timer/index path. Continue broader decompilation across all game systems and the original executable/build layout.
