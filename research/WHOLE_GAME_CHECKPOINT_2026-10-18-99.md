# Whole-game decompilation checkpoint — player combat no-stored-target fallback

## Recovery increment

Added `Func8004AFACNoStoredTargetPath` to `research/player_combat_paths.cpp` for the signed `-1` stored-target case at `0x8004B7A8-0x8004B840`. When no stored actor target exists, the original copies a three-word fallback position into the frame's scratch vector and the target-data record, and sets the stack path flag. All 256 randomized position-word comparisons against the pristine DOL match the frame and target-data writes. Other stored-index branches and the later shared target-update helper remain unverified by this candidate.

This path evidence adds no routine or byte coverage; `func_8004AFAC` remains assembly-backed. All 20 affected player/combat path reports pass after source refresh. The original-source build succeeds with 116 modules. Inventory remains 2,381 functions; 1,364 verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); and 355 SDK/runtime functions. Reconciliation checks 13 inputs. The relocatable build is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue after the fallback copy join at `0x8004B840`: reconstruct the shared target update setup and compare, then address existing target indices and the remaining alternate paths. Continue broader recovery across attack, movement, battle lifecycle, frontend, arena, audio/runtime, and executable layout.
