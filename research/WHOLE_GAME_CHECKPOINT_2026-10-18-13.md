# Whole-game decompilation checkpoint — 2026-10-18 APP_Process state 8

## State-8 teardown/exit path

Added readable C++ recovery for `APP_Process__Fv` state 8 in
`research/app_process_candidates.cpp`, covering `0x8000EF14` through the common
tail join at `0x8000F0E8` (468 bytes of original control flow). The branch
resets the environment, calls two special-event virtual methods when present,
updates audio, cleans up every active player and its shocks, resets OSD/SFX,
shuts down the frontend, sets application-state bytes, clears the frontend
selection fields, and prepares the camera view vectors from original DOL data.

`tools/verify_app_process_state8.py` passes 36 DOL-versus-compiled PPC cases,
varying frame pause mask, player counts 0/1/4, special-event presence and prior
transition state. It compares direct and virtual service traces, argument
values, camera input vector bytes, `0x2D900` game-global bytes, `0x500` match
bytes, application-state bytes, and stack boundary. Service implementations
are return-only hooks; the original `memset` runs in the reference and the
candidate uses an equivalent zero-initialized local vector. Hardware camera
behavior and service internals are outside this branch orchestration claim.

Source change invalidated earlier reports, so the 12-case frame-prefix,
180-case state-6, and 2,048-case state-7 suites were recompiled and rerun; all
pass against the same pristine DOL hash. The inventory now records all four
APP_Process path slices with hash-bound reports and explicitly zero function
and byte-coverage credit. The full routine remains an assembly fallback.

The original-source bundle builds with 109 source modules / 110 object
artifacts. `original_recovered_all.o` is 1,606,752 bytes (SHA-256
`4199524d88eb70b4e00d71341efbff91102fc5e90bd6bab3e1f41d2ab4d8eb06`), a
relocatable nonmatching object. Function-level whole-game totals remain 2,375
routines, 1,342 verified, 263,236 code bytes, 242,820 / 771,668 game-specific
bytes (31.47%), and 673 assembly fallbacks. Axis A and full readable recovery
remain unfinished.

Evidence hashes:

- State 8 report: `1fbc7201da5c48706b7f9aceead4a767e66835b5cab590a66d7c3c175ee3a47c`
- State 7 report: `82148243be68a1054047487cf87643d2d44ed8ea0bb4b7289ab27b6069d2350d`
- State 6 report: `ad0d8175cb504cc317cd1599327a72ad1079c51ad6d10461bb77e3d2da52d275`
- Prefix report: `7a726a65cd4e36b29f2a29ba7a9bb132aff19184c30f5862c39fd7e7cf42a626`
- Candidate source: `ab295a7bfba451368793d9bfbb7de9e61596c6442fa5dfcc232dfb1f26736fc5`
- Progress JSON: `32c5c6db7ed683b29649920a6df5fcaf062eeab5616e54551cb7fbc4e8d167a6`
- Progress Markdown: `9ba8005f7f105b0169d55de1446ff261f1568e75bb5f91fd134220f3d7d079e6`
- `BASELINE_MANIFEST.json` remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

Files changed since baseline in this increment:

- `research/app_process_candidates.cpp`
- `tools/verify_app_process_state8.py`
- `tools/build_full_game_inventory.py`
- refreshed `tools/verify_app_process_{preamble,state6,state7}.py` output reports
- `build/research/app_process_state8.elf`, `.ld`, verification JSON
- refreshed state-6, state-7, and preamble ELFs/reports
- `build/research/app_process_candidates.o`
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json/.md`, `research/MERGED_DECOMP_PROGRESS.json/.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint

No Git metadata is present in this checkout; the path list records this
increment instead of a Git diff. `BASELINE_MANIFEST.json` remains unchanged.

## Next work

Continue with the remaining `APP_Process` states, starting with state 1's
frontend path and then state 2's load/transition cases. State 3's match setup
and state 5's live gameplay path remain the largest branches. Keep each path
report scoped and do not credit the parent function until its entire control
flow is recovered and verified; continue through the whole-game backlog after
this lifecycle function.
