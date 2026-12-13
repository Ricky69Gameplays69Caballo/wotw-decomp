# Whole-game decompilation checkpoint — 2026-10-18 APP_Process state 7

## State-7 gameplay/pause path

Extended `research/app_process_candidates.cpp` with readable C++ for the
`APP_Process__Fv` state-7 path (`0x8000EC9C` to the common-tail join at
`0x8000F0E8`, 632 bytes of original control flow). The implementation models
controller and event updates, pause/resume audio and shake behavior, the pause
latch at `0x800FCC90`, conditional OSD work, transition gating, special-event
virtual dispatch, per-player processing/effects, and final audio processing.

`tools/verify_app_process_state7.py` passes 2,048 original-DOL-versus-compiled
PPC executions. The fixture matrix covers pause masks/latch state, combinations
of transition/menu/ready/effect gates, player counts 0/3, active player flags,
special-event presence and suppression, and allocator return 0/1. It compares
ordered direct and virtual call traces/arguments, all `0x2D900` game-global
bytes, pause-latch bytes, application-state bytes, and stack boundary. Called
services and the virtual method are return-only trace hooks; allocator return
is fixture-controlled. Their internals are outside the branch orchestration
claim. Other states remain assembly.

The state-7 differential caught and fixed three translation errors before the
pass: a player effect object offset, the transition-ready gate polarity, and
the pause-latch value written when resuming. The 180-case state-6 suite and
12-case frame-prefix suite were recompiled and rerun against the updated source;
both pass. The original-source bundle was rebuilt successfully with 109 source
modules and 110 object artifacts. `original_recovered_all.o` is 1,603,672 bytes
(SHA-256 `ec81335798d4133191c217c4bf570d9c1ddfb7cb98fb7f8d7d1cc87f4e5228d3`),
relocatable and nonmatching.

`research/FULL_GAME_PROGRESS.json/.md` now track the three passing path slices
separately with report hashes and zero function/byte credit. Whole-function
inventory remains 2,375 routines, 1,342 verified / 263,236 code bytes,
242,820 / 771,668 game-specific bytes (31.47%), and 673 assembly fallbacks.
`APP_Process__Fv` remains an assembly fallback at function level. Full-game
readable recovery and matching DOL are unfinished.

Evidence hashes:

- State 7 report: SHA-256 `638aa059545fd9ece790377b520b2ddae56ba99c2ec9ca342287ff2e48c5d75e`
- State 6 report: SHA-256 `b93614a675c71f44d3ad168c53701d594fda1de8a596c119bffef9f770c11c36`
- Prefix report: SHA-256 `f7fda59b29d5d8a77c4e14ab73569025c0d0597e06b5473cc7af7fd17dfe0a65`
- Candidate source: SHA-256 `68696554a2842449ce8009ca3456ea691cd84012aa4db740d5f03b9c65092300`
- `BASELINE_MANIFEST.json` remains SHA-256
  `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

Matching toolchain observation remains limited to this: exact legacy compiler
executables were not found on PATH. Their presence elsewhere has not been
ruled out. Zig/LLD builds the recovered source bundle but not a matching DOL.
No primary PC-port files or proprietary game assets were modified.

Files changed since baseline in this increment:

- `research/app_process_candidates.cpp`
- `tools/verify_app_process_state7.py`
- `tools/verify_app_process_state6.py` and `tools/verify_app_process_preamble.py` reports refreshed
- `tools/build_full_game_inventory.py`
- `build/research/app_process_state7.elf`, `.ld`, and verification JSON
- `build/research/app_process_state6.elf` and verification JSON
- `build/research/app_process_preamble.elf` and verification JSON
- `build/research/app_process_candidates.o`
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json/.md`, `research/MERGED_DECOMP_PROGRESS.json/.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint

No Git metadata is present in this checkout; this path list replaces a Git
diff for this increment. `BASELINE_MANIFEST.json` is unchanged.

## Next work

Continue `APP_Process` at state 8 (`0x8000EF14`) and its teardown/exit path, then
move through the remaining original gameplay systems. The whole-game objective
is still active and both completion axes remain unfinished.
