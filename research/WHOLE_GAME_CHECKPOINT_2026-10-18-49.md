# Whole-game decompilation checkpoint — 2026-10-18 player combat path

## Recovered path

Recovered `Func8004AFACNullTargetPath` for the early exit in `func_8004AFAC` at DOL `0x8004AFAC-0x8004B018`, followed by the shared epilogue at `0x8004D7D0-0x8004D7F4`. The path applies when the current target handle at `instance+0x68` resolves to a zero first word and the owner's pending-target field at `owner+0x87B8` is zero. It writes three zero floats to the output position and returns float zero.

`tools/verify_player_combat_paths.py` passes 256 deterministic pristine-DOL comparisons. The verifier checks FPR1, output and guard bytes, all 0x400 bytes of the instance, the owner field, GPR14-GPR31 preservation and stack restoration. Report: `build/research/player-combat-null-target-path-verification.json`, bound to DOL SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab` and source/linker/verifier hashes. The ordinary target-processing branch remains unimplemented here. This is path-level evidence only, with zero function or byte inventory credit.

The new `research/player_combat_paths.cpp` module is included in `tools/build_original.py`; the original-source relocatable bundle compiles 112 source modules successfully. It is not a linked or matching DOL. No boot/play validation was run.

## Current whole-game status

Inventory: 2,379 routines, 1,351 reconstructed-and-verified functions, 267,240 verified code bytes total (246,824 game-specific bytes, 31.99% of the 771,668-byte game-specific denominator), 671 game assembly fallbacks totaling 491,020 bytes, and 355 SDK/runtime functions totaling 172,972 bytes. Full readable recovery and matching-DOL work remain unfinished.

## Baseline diff for this increment

`BASELINE_MANIFEST.json` and `baserom.dol` were left untouched. This increment's relevant added files are `research/player_combat_paths.cpp`, `research/player_combat_paths.ld`, `tools/verify_player_combat_paths.py`, and `build/research/player-combat-null-target-path-verification.json`. Relevant modified files are `tools/build_original.py`, `tools/build_full_game_inventory.py`, `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.json`, `research/MERGED_DECOMP_PROGRESS.md`, `WORKSPACE_STATUS.txt`, and `NEXT_STEPS.txt`. Build objects and the original build manifest are generated under `build/original-build/`.

SHA-256 (added sources and verification evidence):

- `research/player_combat_paths.cpp`: `158eb1490f4f9ef600fa62745318f428c173a3875786380e6a8f435d62d67b5f`
- `research/player_combat_paths.ld`: `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`
- `tools/verify_player_combat_paths.py`: `82dc3c598d8a8349497ff40c606ba5edc05b58a63b0b2f9f68460ba9099b155c`
- `build/research/player-combat-null-target-path-verification.json`: `ec4ea0b710ddeaf1b06152d8ae250879b8cfb75243a3993b6005e84711c899a0`

## Next work

Continue through `func_8004AFAC`'s normal target-processing branch from `0x8004B018`, recovering bounded state paths and dependency behavior against original traces. Keep the full executable scope active across battle rules, arenas/events, frontend/audio/runtime, and data/link layout. Refresh reports and the original-source bundle as each path is integrated.
