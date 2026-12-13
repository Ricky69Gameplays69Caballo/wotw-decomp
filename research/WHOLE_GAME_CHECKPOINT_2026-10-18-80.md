# Whole-game decompilation checkpoint — environment renderer event paths

## Work completed

Expanded and revalidated the bounded `RenderObjects__12CEnvironment` C++ path
candidate. The differential verifier passes 450 cases against the pristine DOL,
covering ordinary statuses 1/2/3/4/6/7/9/11 and status 5's event geometry at
every one of the 50 object slots. Event cases include all four mode/event
pairs, both geometry-name selector outcomes, nonmatching mode/event pairs, and
the status-5 alternate geometry selection. The run compares complete environment
memory, paired call order/arguments, and stack state. Status 6 runs the original
shadow routine only through its `+0xC8 == 0` early return. Counted groups 8/10/13,
full shadow rendering, and mixed active-slot interactions remain unverified.

The candidate is path-only evidence. The 2,880-byte parent remains assembly
fallback; no routine or byte coverage is awarded. Corrected the reverse map:
only status 5 uses event geometry selection, statuses 7 and 11 take the ordinary
transform path, there are four supported mode/event selector pairs, and the
geometry copy size is 0x9C bytes.

## Reproducibility and status

- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.
- `BASELINE_MANIFEST.json` SHA-256 remains
  `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.
- Verifier: `tools/verify_environment_render_ordinary_statuses.py`.
- Report: `build/research/environment-render-paths-verification.json` (450 cases;
  source, DOL, verifier and ELF hashes recorded).
- Original-source build: `tools/build_original.py` succeeded; 114 source modules
  produced the relocatable object `build/original-build/original_recovered_all.o`.
- Inventory: 2,381 routines; 1,361 verified; 270,176 verified code bytes,
  32.3663% of the 771,668-byte game-specific denominator; 665 assembly fallback
  routines / 489,944 bytes; 355 SDK/runtime routines / 172,972 bytes.
- Reconciliation: 13 inputs checked; 32.36625077105698% verified game-code
  bytes. No whole-game boot/play validation. This is not a matching DOL.
- The legacy compiler/linker matching-DOL track remains unfinished; see the
  current progress report for the toolchain limitation.

## Files changed in this increment

- Modified: `tools/verify_environment_render_ordinary_statuses.py`,
  `research/c_environment_render_map.md`, `NEXT_STEPS.txt`,
  `WORKSPACE_STATUS.txt`, `research/FULL_GAME_PROGRESS.json`,
  `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.json`,
  `research/MERGED_DECOMP_PROGRESS.md`.
- Added: `research/WHOLE_GAME_CHECKPOINT_2026-10-18-80.md`.
- `BASELINE_MANIFEST.json` and `baserom.dol` preserved. The inventory tracks the
  workspace delta; generated build/test artifacts stay under `build/`.

## Next whole-game work

Resume audio parser recovery at the opcode-4 ARAM-source and copy-failure paths,
then command errors/status and remaining handlers. Continue CEnvironment counted
subobjects and full shadow behavior, `func_80031FBC`, terrain collision/movement,
and high-impact combat, lifecycle, frontend, runtime, and data-layout paths.
Maintain separate progress axes for readable behavior and original-binary
matching.
