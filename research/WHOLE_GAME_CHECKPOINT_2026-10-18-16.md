# Whole-game decompilation checkpoint — 2026-10-18 APP_Process state-2 stage 5

## Audio/frontend startup

Added a readable C++ translation of state-2 frontend stage 5 in
`research/app_process_candidates.cpp` (original path `0x8000DC5C`–`0x8000DD08`
plus the shared stage increment). It loads frontend audio and music, applies
master volumes from the original globals, starts music, changes the primary
application state, starts the fade and MPEG frontend, configures projection
matrices and black-as-alpha, resets timers, and advances the stage from 5 to 6.

`tools/verify_app_process_state2_stage5.py` passes 8 DOL-versus-compiled PPC
cases. It checks exact integer and floating-point call arguments, including
zero, signed zero, infinities, and a NaN payload in the volume values; it also
compares call order, game/frontend globals, application-state bytes, and stack
boundary. All called services are return-only hooks, so audio, MPEG, renderer,
and timer internals remain outside the claim.

Because the candidate source is shared, the prefix, state 1, state-2 stages 2/4,
states 6, 7, and 8 were recompiled and rerun; all pass. The original-source
bundle builds successfully with 109 modules and 110 object artifacts.
`original_recovered_all.o` is 1,612,836 bytes (SHA-256
`6ed85aea14c3c894a43a13bf2f13836390eefa43604312494bc28bbed2036a5e`), a
relocatable nonmatching object.

The inventory tracks seven path segments with hash-bound verification and no
function-count or byte-coverage credit. Whole-function totals remain 2,375
routines, 1,342 verified / 263,236 code bytes, 242,820 / 771,668 game-specific
bytes (31.47%), and 673 assembly fallbacks. APP_Process remains assembly at the
function level; its other state paths and the rest of the game are unfinished.

Evidence hashes:

- Stage 5 report: `025d0f9964e7fddb88575b0ad6f835eace42c9916d896a4be3d7b3b69155462b`
- State-2 stages 2/4 report: `5b57bf7ccf05f459e48b9ecdfdffd8f08e49ca3b5b2c8cab487f3c37e565c759`
- State 1 report: `cd7170dc4060037b699c7f5f8fd5dfc058aaaa43541687853c163ab393ea8fe9`
- State 8 report: `e3e4bf158d70cfab6d8311b06d5d1e8e23ca83182f6c8ebcaa4db9399a739d00`
- State 7 report: `50713cf66acc214c911ce79b745b7db1cc050819d0e857ec10d1816c9f237845`
- State 6 report: `11f47168e074520eb4a86a5912dcad0b35d16fd6f5bb271e6fd3140162713718`
- Prefix report: `4f6f993a3a57bada1506e30968e09718e3d02bb5432c8cced556067d87c2803e`
- Candidate source: `470d179648241b02098d0ed3af978c6dc217c85a4f6aee5d44a45dd2deb196cc`
- Progress JSON: `6326566acb5f836c9cf677310ef71fb79dcc5b5972251e17d7b474b85344e892`
- Progress Markdown: `40ca572c1be5f041e0e08cc07a407c3cedeb7c08f474fb571ded7891cfd12135`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Files changed since baseline in this increment:

- `research/app_process_candidates.cpp`
- `tools/verify_app_process_state2_stage5.py`
- `tools/build_full_game_inventory.py`
- refreshed verification reports and ELFs for the prefix and states 1, 2, 6, 7, and 8
- `build/research/app_process_state2_stage5.elf`, `.ld`, and verification JSON
- `build/research/app_process_candidates.o`
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json/.md`, `research/MERGED_DECOMP_PROGRESS.json/.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint

No Git metadata is present in this checkout, so the file list records this
increment instead of a Git diff. `BASELINE_MANIFEST.json` remains unchanged.

## Next work

Recover state-2 stage 0's reset/event path, then stages 1 and 3; retain clear
gaps for any stages that remain. Continue into the large top-level state-3
match setup and state-5 gameplay branches, then keep advancing across the full
executable. Both completion axes remain unfinished.
