# Whole-game decompilation checkpoint — 2026-10-18 APP_Process state 6

## State-6 pause/resume reset branch

Extended `research/app_process_candidates.cpp` with a readable translation of
`APP_Process__Fv` state 6, from `0x8000EAC4` through the branch to the common
join at `0x8000F0E8` (472 bytes of original control flow). The branch resets
application flags, clears prior transition fields, invokes fade/time/event,
sound, environment and camera services, performs the adjusted special-event
virtual call when present, resets each active player twice, restarts music,
resets the OSD, and advances the primary state byte to 7.

`tools/verify_app_process_state6.py` passes 180 executions of the pristine DOL
path versus compiled PPC C++. Fixtures vary nine match-mode values, player
counts 0 through 4, the match-state flag, and presence/absence of the special
event. It compares ordered direct/virtual call traces and arguments, all 0x2D900
game-global bytes, four application-state bytes, and the original/candidate
stack boundary at the branch join. The called services and virtual method are
return-only trace hooks; their internals are outside the claim. This recovers
only the state-6 orchestration path. Other state branches and the remaining
`APP_Process__Fv` code are still assembly fallbacks and receive no recovery
credit from this branch fixture.

The earlier frame-prefix suite was rerun after extending the source and still
passes all 12 cases. Both verification reports bind the current source hash and
pristine DOL identity. The source remains registered in `tools/build_original.py`;
the original-source bundle builds successfully with 109 modules and 110 object
artifacts. `original_recovered_all.o` is 1,599,988 bytes (SHA-256
`0a4087ccfab33d8abcc6f7e701cfd196b6970bae022bad6ba2d978c00eb31de2`), a
relocatable research bundle rather than a full game DOL.

The refreshed inventory remains at 2,375 routines, 1,342 verified routines /
263,236 code bytes, 242,820 / 771,668 game-specific bytes (31.47%), and 673
assembly fallbacks. The branch helper does not map to an independently sized
DOL function, so the function inventory correctly continues to classify the
full `APP_Process` routine as assembly. Both full-game completion axes remain
unfinished.

Matching-tool check this turn: `Get-Command` found no `ngccc.exe`,
`mwldeppc.exe`, `mwldppc.exe`, `powerpc-eabi-gcc.exe`, or `powerpc-eabi-ld.exe`
on PATH. This does not establish that no copy exists elsewhere; exact legacy
compiler/linker availability remains unconfirmed. The available Zig/LLD build
succeeds but does not claim instruction or whole-DOL matching.

`BASELINE_MANIFEST.json` is unchanged (SHA-256
`5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). The
workspace still has no Git metadata, so this relative-path list is the recorded
change set for this increment:

- `research/app_process_candidates.cpp`
- `tools/verify_app_process_state6.py`
- `tools/verify_app_process_preamble.py` report refreshed
- `build/research/app_process_state6.elf`, `.ld`, and `app-process-state6-verification.json`
- `build/research/app_process_preamble.elf` and `app-process-preamble-verification.json`
- `build/research/app_process_candidates.o`
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json/.md` and `research/MERGED_DECOMP_PROGRESS.json/.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint

## Next work

Recover and differentially verify the following application state path(s) in
`APP_Process__Fv`, beginning with state 7, and then continue across the global
backlog. Do not reclassify the encompassing function until its full control
flow is readable and verified. Whole-game recovery and a matching DOL remain
in progress.
