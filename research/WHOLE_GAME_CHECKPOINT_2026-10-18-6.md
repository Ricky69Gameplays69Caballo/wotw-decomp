# Whole-game decompilation checkpoint — 2026-10-18 event dispatcher

## APP_HandleEvents recovery

Added readable C++ for `APP_HandleEvents__FUiUiUi` at `0x8000C6FC` (1,704
bytes) in `research/app_event_candidates.cpp`. The routine covers reset,
scene/fade transitions, pause/resume, round completion, player-finish events,
and post-match audio cleanup. Comparing the full configured state regions
against the pristine DOL confirms the direct writes, including byte-sized state
updates and four player animation/audio records.

`tools/verify_app_handle_events.py` passes 27 cases against DOL SHA-1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Cases span all nine event IDs
(`0x100`, `0x101`, `0x102`, `0x103`, `0x107`, `0x108`, `0x400`, `0x401`,
`0x402`) with significant branches for reset phases, transition substates,
match limits, duplicate suppression, last-player handling and result cleanup.
Each case compares 190,560 bytes of game, match, fade, and global state, and
matches the ordered dependency trace. This is branch-focused coverage, not
exhaustive enumeration of all input and persistent-state values. Audio, save,
event, shake and fade callees are explicit return-only doubles; the scene's
virtual method uses a fixture `blr`. Their internal behavior is outside this
routine's verification claim.

## Original-source bundle and inventory

Added `research/app_event_candidates.cpp` to `tools/build_original.py`, giving
the relocatable original-source bundle 107 source modules and 108 object
artifacts including its aggregate. The bundle rebuilt successfully as
`build/original-build/original_recovered_all.o`; it is not a full DOL and does
not establish instruction/data matching. Inventory ingestion now verifies the
source, verifier, linker script, and candidate ELF hashes before granting
credit.

Refreshed inventory: 2,375 routines; 1,304 verified routines / 260,508 code
bytes; 240,092 / 771,668 game-specific bytes (31.11%); 20,416 / 193,388
SDK/runtime code bytes; 42 unverified source candidates / 2,860 bytes; 674
assembly fallbacks / 496,756 bytes; and 355 SDK/runtime routines / 172,972
bytes. `tools/reconcile_decomp_progress.py` refreshed the merged progress
report. Both whole-game axes remain unfinished.

## Evidence hashes

| Artifact | SHA-256 |
| --- | --- |
| `research/app_event_candidates.cpp` | `a1ecdb20f27b1712f7559a9a32ee1176f487fae5292be0e4fc164fede6ae15da` |
| `tools/verify_app_handle_events.py` | `9bca6a9d4dce9f3b1bcf87e321a757968745a48eb405f35731c4fd6e0b4ceeb4` |
| `tools/build_original.py` | `1a4e2381d3693e1d0220bcff275a829ba3ff7be48a3e3376fdf7279a76197e23` |
| `tools/build_full_game_inventory.py` | `cb4a015c729f7e0a9f0702125428709c53598476d6ffe508eee0c725f818f469` |
| `build/research/app_event_candidates.o` | `ed6ea5ce1573e70703b6b907fe4f7ef8a4061848c7731ad2b29e1bd55ea5f596` |
| `build/research/app_event_candidates.elf` | `fecdae29d171dd03dda71e3792172ee2ca14e49da19661fd6531f0c999cb3746` |
| `build/research/app-handle-events-verification.json` | `a69dbb6b705aa780d25d8d71c86aa871d7d7360ac351514ea2566978faf0fb6c` |
| `build/original-build/original_recovered_all.o` | `a71b3b5ef84ef0d8cad8be1f724d05ad1b65c5c7590df006446f37fa9b27186c` |
| `build/original-build/original_build_manifest.json` | `49f42f3189adcbfe6563764af5c67e140812d5e09e6c15676ae6fb3ed469c303` |
| `research/FULL_GAME_PROGRESS.json` | `f7f866092acff891f03d42d24d0d2add93567cc7460314104108a3c29c4a7a01` |
| `research/FULL_GAME_PROGRESS.md` | `98413d45ca9edd6741ca7900d7263c34de75b14e81dd769d70c8a74ed8694119` |
| `BASELINE_MANIFEST.json` | `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` |

`BASELINE_MANIFEST.json` remains unchanged. The primary PC-port repository and
original game assets were not modified.

## Changed source and research files

- Added `research/app_event_candidates.cpp`.
- Added `tools/verify_app_handle_events.py`.
- Updated `tools/build_original.py` and `tools/build_full_game_inventory.py`.
- Refreshed `research/FULL_GAME_PROGRESS.json`,
  `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.json`,
  and `research/MERGED_DECOMP_PROGRESS.md`.
- Updated `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt`.
- Added this checkpoint. Build objects, ELF files, and reports remain under
  `build/`.

## Next work

Continue the application lifecycle path through `APP_Process__Fv` at
`0x8000D8D4` (6,204 bytes). Bound a meaningful state/event slice or recover a
direct high-value callee, then verify it against the pristine DOL, integrate it
into the relocatable original-source build, and refresh inventory. Continue
across gameplay, collision/movement, player/combat, world, frontend and runtime
systems; do not treat this dispatcher checkpoint as whole-game completion.
