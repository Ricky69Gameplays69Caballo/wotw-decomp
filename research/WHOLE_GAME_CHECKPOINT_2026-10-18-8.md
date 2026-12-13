# Whole-game decompilation checkpoint — 2026-10-18 HUD verification refresh

## OSD player-marker/HUD renderer

Refreshed hash-bound evidence for the existing readable `func_80060C4C` C++
candidate at `0x80060C4C` (1,688 bytes) in `research/player_candidates.cpp`.
`tools/verify_hud_render.py` passes 282 comparisons against the pristine DOL
(`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`). It compares exact ordered service
traces for the marker quad/color/texture, angle calls, BERF alarm shader and
geometry, and repeated icon rows. Its matrix exercises all 256 HUD mode-byte
values, four layout indices, player indices and slots, eight palette indices,
16 marker texture variants, repeated-icon counts 0/1/2/3/6, and active/inactive
alarms, along with stack-pointer and register-preservation checks. Renderer and
shader services are captured at sinks; their hardware implementation is
outside this routine's claim.

The prior report had stale source hashes for `player_candidates.cpp`,
`player.ld`, and `verify_player.py`, so inventory had withheld verification
credit. The refreshed report binds the current player source, verifier,
candidate ELF, DOL and shared harness. `func_80060C4C` is now recorded as
verified and compiled in the existing original-source bundle.

## Current inventory and build

The existing relocatable original-source bundle remains successful with 108
source modules and 109 object artifacts including the aggregate. No source
module changed in this increment; the aggregate remains 1,595,440 bytes and is
not a matching DOL.

Refreshed inventory: 2,375 routines; 1,342 verified / 263,236 code bytes;
242,820 / 771,668 game-specific bytes (31.47%); 20,416 / 193,388 SDK/runtime
code bytes; 5 unverified source candidates / 164 bytes; 673 assembly fallbacks /
496,724 bytes; and 355 SDK/runtime routines / 172,972 bytes. Both whole-game
axes remain unfinished.

## APP_Process analysis status

`APP_Process__Fv` at `0x8000D8D4` remains a 6,204-byte assembly fallback. Its
top-level dispatcher synchronizes the primary state byte from
`lbl_80194BB8[0]` to `[1]`, then selects states 0 through 8. The common prefix
calls two frame services and `InformNewGameFrame`; it updates the game-frame
counter only when the pause/loading mask at game-global `+0x500` is clear. The
state branches perform frontend/loading transitions, full match/character
initialization, pause/resume handling, live gameplay processing and teardown.
The verified `APP_ResetMemHeap`, `LoadData__9CFrontEndUc` and
`TIME_UpdateGameFrameCounter__Fv` routines are direct callees in these paths.
No readable `APP_Process` source or verification credit is claimed yet; full
state translation and bounded per-state DOL fixtures remain the next task.

## Evidence hashes

| Artifact | SHA-256 |
| --- | --- |
| `research/player_candidates.cpp` | `e73add6747e1386231a12918acf7881f3b9771f1d7bf7b7be41fd72b339b584f` |
| `tools/verify_hud_render.py` | `17debca07acf8f91fd89cbd45755b596fa633b8b653a6e9a639b0a9d470eadc9` |
| `tools/build_player_verification.py` | `becaa2cd02d5963df94aa8a28c6b752ecd8dde4d35a5f21666b1e647f981eca2` |
| `tools/verify_player.py` | `8a6af912d0648bfa92ced9530aa8fb31d416a0a21085af1bd8b4600e4d261c97` |
| `build/research/player_candidates.elf` | `dc35f53a068d5155bbd229947705d5afe845dd97e3628f87d344151b951c5ee4` |
| `build/research/hud-render-verification.json` | `25de9150dc53e566a89777352e9112e860684642f38c97eb9e258213fe0c78cd` |
| `build/original-build/original_recovered_all.o` | `d66cdff3a3aa7b76b309c783c0f09e1da9e4ef47d38584a253488f44183ef836` |
| `build/original-build/original_build_manifest.json` | `9c19b1a83e03c6061bea9ad0de869f73cabcd8eedc40f11bb541b527c14eafce` |
| `research/FULL_GAME_PROGRESS.json` | `10bb5193b91ef8b642b3d90aed5e3fb571a58612919fb24f3acf6f1d36053c5e` |
| `research/FULL_GAME_PROGRESS.md` | `05eda77a934ca5f13a95fbdc2501114863628cae4cdb211c6a56d71990a82d9f` |
| `BASELINE_MANIFEST.json` | `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` |

`BASELINE_MANIFEST.json` remains unchanged. No primary PC-port files or
proprietary game assets were modified.

## Files changed in this increment

- Refreshed `build/research/hud-render-verification.json` and its ELF under
  `build/research/`.
- Refreshed `research/FULL_GAME_PROGRESS.json/.md` and
  `research/MERGED_DECOMP_PROGRESS.json/.md`.
- Updated `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt`.
- Added this checkpoint. No candidate source or original-source build inputs
  changed in this increment.

## Next work

Continue original `APP_Process__Fv` recovery, beginning with a structured
translation of its common frame prefix and state-specific branches. Bind each
test to the pristine DOL and candidate ELF; account for virtual calls,
state/global mutations and service traces. Complete the full function before
reclassifying its 6,204 bytes from assembly fallback. Then continue across all
remaining gameplay, movement/collision, player/combat, world, frontend, audio
and runtime systems.
