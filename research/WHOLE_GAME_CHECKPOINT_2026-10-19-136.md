# Whole-game decompilation checkpoint — CEnvironment state-2 effect dispatches

## Recovered and verified

Added two readable C++ paths for state-2 counter thresholds in `func_80031FBC` (`0x80031FBC`), complementing the existing state-1/state-2-counter/state-3 paths:

- At counter `0x13 -> 0x14`, the object subfield `+0x70` selects `CreateEffect` variant 5 when zero and 7 when nonzero. The call uses effect type `0x27`, position `object+0x1B6C`, float scale `0.0`, and zero/null remaining parameters. The verifier captures and compares `r3-r10` and `f1` at the callee boundary, plus the full environment and saved state. It passes 456 cases.
- At counter `0x45 -> 0x46`, the object transitions to state 3. Arena 0 with subtype 7 dispatches effect `0x30`; arena 8 with subtype 6 dispatches `0x32`; arena 1 with subtype 8 dispatches `0x34`. The verifier passes 1,330 cases across all arena IDs, all object slots, subtype matches/misses, and randomized combinations. `CreateEffect` arguments are intercepted and compared; its 30,280-byte body remains an unresolved external dependency.

All seven `func_80031FBC` path verifiers are current against the same candidate source and pass 8,751 cases total. They execute the complete original routine from the pristine DOL and compare the full environment allocation and relevant saved registers; floating-point paths check preserved FPRs. Other statuses and subtypes remain incomplete, so the parent remains assembly-backed. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Build and inventory

Original-source relocatable build succeeds with 120 source modules/121 artifacts; `original_recovered_all.o` SHA-256: `9d7d6b84517f380ff4d3b3e3b9caebfe97cdeb396247867ad8ef66a3a1ac7357`. It is not a matching DOL. Inventory records seven path-level entries with zero function/byte credit. Coverage remains 1,365/2,381 functions and 270,452/771,668 game-specific bytes (32.4020%), with 661 assembly fallbacks/489,668 bytes and 355 SDK/runtime routines/172,972 bytes. Inventory generation and 13-input reconciliation pass. No boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/environment_process_paths.cpp` — SHA-256 `e6506868a36cad6fada0973a736a516d39ed06db481413fcc440bb7dab8bdd95`
- `research/environment_process_paths.ld` — SHA-256 `f0409223e37a3b1a5df0a7690ce86ff18dd57c6791d00cb94c6f440f3e9b697e`
- `tools/verify_environment_state2_threshold20_path.py` — SHA-256 `ed68b02bb71564511894f0e9947e37da81791490f9cc13963e2c73565edbfd7f`
- `tools/verify_environment_state2_threshold70_all_arenas.py` — SHA-256 `f29f052c12c1aa2dc25a90cc5df4f727fa5d0cb194746b27aec0d10963ca29ff`
- Five supporting state-path verifiers under `tools/`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- Seven hash-bound reports under `build/research/environment-*-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next

1. Continue `func_80031FBC` through state-3 subtype 2's scan and the remaining object states; map helper calls and global/data inputs before expanding paths.
2. Add caller-driven environment fixtures to check interactions between multiple nonzero object states.
3. Continue across the whole-game backlog: collision/movement callers, player/combat, battle lifecycle, arenas, frontend, audio/runtime and executable layout/matching.

The whole-game decompilation remains active and incomplete.
