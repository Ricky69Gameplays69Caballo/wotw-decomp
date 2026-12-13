# Whole-game decompilation checkpoint — 2026-10-18 state-6 inventory refresh

`research/FULL_GAME_PROGRESS.json/.md` now record two passing `APP_Process`
path-level recoveries separately from the function and byte totals: the common
frame prefix (12 differential cases) and state-6 pause/resume reset path (180
cases). The entries include the source, report hash, DOL identity and scope;
they explicitly grant no function-count or byte-coverage credit. The 2,375
routine inventory is unchanged at 1,342 verified routines, 263,236 code bytes,
242,820 / 771,668 game-specific code bytes (31.47%), and 673 assembly
fallbacks. `APP_Process__Fv` remains a full-function assembly fallback.

The inventory's legacy compiler audit wording was corrected to match this turn's
observation: `Get-Command` did not locate ProDG `ngccc.exe`, Metrowerks
`mwldeppc.exe`/`mwldppc.exe`, or devkitPPC `powerpc-eabi-gcc.exe`/`ld.exe` on
PATH. This was not a full-disk search, so installation elsewhere and exact
compatibility remain unresolved. The source bundle built with Zig 0.15.2 and
LLD 23.0.0, but is a relocatable object rather than a full or matching DOL.

Current hash-bound state-6 report:
`build/research/app-process-state6-verification.json` (SHA-256
`5e7234b3e44a38cd57a759b114d29d34592026efc7c0b1e93c17ca2a052803fa`). Current
source SHA-256 is `b77e5d83ea0feaa6707e7dd96ff2378ea89ac44e93472ccb3664fadf711e984f`.
The original-source aggregate is 1,599,988 bytes, SHA-256
`0a4087ccfab33d8abcc6f7e701cfd196b6970bae022bad6ba2d978c00eb31de2`.
`BASELINE_MANIFEST.json` remains unchanged.

Files changed since the baseline for this increment:

- `research/app_process_candidates.cpp`
- `tools/verify_app_process_state6.py`
- `tools/verify_app_process_preamble.py` report refreshed after source changes
- `tools/build_full_game_inventory.py`
- `build/research/app_process_state6.elf`, `.ld`, and verification JSON
- `build/research/app_process_preamble.elf` and verification JSON
- `build/research/app_process_candidates.o`
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json/.md`
- `research/MERGED_DECOMP_PROGRESS.json/.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint

No Git metadata is present in this checkout, so this list documents changed
paths instead of a Git diff. `BASELINE_MANIFEST.json` SHA-256 remains
`5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Next work

Continue with `APP_Process` state 7 at `0x8000EC9C` (gameplay frame processing)
and trace its state/global dependencies through the common tail. Then continue
the whole-game backlog. The full-game objective and both completion axes remain
in progress.
