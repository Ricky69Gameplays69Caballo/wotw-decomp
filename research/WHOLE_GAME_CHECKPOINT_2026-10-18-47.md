# Whole-game decompilation checkpoint — 2026-10-18 contiguous input-filter recovery

## New recovered paths

Recovered and differentially verified two more readable C++ paths in `research/player_input_candidates.cpp`:

- `FilterInvalidInputsModeStateMaskPath`, DOL `0x800385B0-0x800388EC` (828 bytes), 9,216 cases.
- `FilterInvalidInputsOwnerDistanceMaskPath`, DOL `0x800388EC-0x80038958` (108 bytes), 1,264 cases. This split selects the owner-distance mask around the threshold at `0x800F3F50`, including threshold edges, infinities, NaN, randomized float bit patterns and owner gate values.

Together with the previous verified prefix, environment/effect, and mode/timer slices, path-level C++ verification now covers the contiguous `FilterInvalidInputs` range `0x80038258-0x80038958` (1,792 bytes). Each path has its own DOL/source/linker/verifier/ELF hash-bound report and is explicitly path-level evidence; none earns whole-function or byte-coverage credit. The parent function continues through `0x80038DF0` and remains assembly-backed as a whole.

## Build and inventory

All five path verifiers were rerun against the final shared source and pass: 4,096, 60, 4,096, 9,216, and 1,264 cases. The original-source relocatable build succeeds with 111 modules; inventory generation and reconciliation succeed. Whole-function totals remain 2,379 routines, 1,350 verified / 264,244 code bytes, including 243,828 game-specific bytes (31.60% of the 771,668-byte denominator); 2 unverified source candidates / 1,860 bytes; 672 assembly fallbacks / 494,016 bytes; and 355 SDK/runtime routines / 172,972 bytes. The build remains nonmatching. `BASELINE_MANIFEST.json` and original assets remain unchanged.

## Next work

Continue from `0x80038958` through the remaining body to `0x80038DF0`, including the `IsOtherPlayerGrabable` dependency, button masks, character/state exceptions, effects and final word stores. Then complete a whole-function harness before moving across player/combat, battle lifecycle and the remaining game systems. Full-game recovery remains incomplete.
