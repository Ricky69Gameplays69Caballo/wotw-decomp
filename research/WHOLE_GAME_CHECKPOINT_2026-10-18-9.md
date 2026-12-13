# Whole-game decompilation checkpoint — 2026-10-18 APP_Process prefix

## APP_Process common frame prefix

Added readable C++ recovery of the common frame prefix in
`research/app_process_candidates.cpp` as `APP_ProcessFramePreamble__Fv`. It
reconstructs the calls to `func_80008BA0`, `func_80009234`, and
`InformNewGameFrame__13CEventManager`, applies the original `0x00FFFF00`
pause/loading gate for `TIME_UpdateGameFrameCounter__Fv`, and synchronizes the
state byte at `0x80194BB8`.

`tools/verify_app_process_preamble.py` passes 12 differential cases against the
pristine DOL. The original runs from `APP_Process__Fv` entry through the join at
`0x8000D95C`; the shared service callees are return-only hooks in both runs.
Tests vary mask bits at and around the selected range, equal/unequal state bytes,
check exact service order/arguments, the counter gate and final state bytes.
This is limited evidence for the prefix only. State-specific logic and the
remaining 6,068 bytes of `APP_Process__Fv` have not been recovered or verified.
The full function remains an assembly fallback and receives no inventory
recovery credit from this helper report.

The new source module is included in `tools/build_original.py`. The available
Zig/LLD relocatable original-source bundle builds successfully with 109 source
modules and 110 object artifacts. `original_recovered_all.o` is 1,597,240 bytes
(SHA-256 `ffac37613cdc44ce78b2075db13f3edbb1256f90565ce50ad15ff2039d1cd504`);
it is not a full or matching DOL. The fresh inventory remains 2,375 routines,
1,342 verified routines / 263,236 code bytes, 242,820 / 771,668 game-specific
bytes (31.47%), 673 assembly fallbacks, and both completion axes unfinished.

Verification report: `build/research/app-process-preamble-verification.json`.
Its source, verifier, linker script, ELF, and DOL hashes are recorded in the
report. `BASELINE_MANIFEST.json` remains unchanged (SHA-256
`5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).
No primary PC-port files or proprietary game assets were modified.

## Next work

Continue `APP_Process__Fv` past the dispatch join, recovering and verifying each
state path and its DOL-observed mutations/service traces. Do not reclassify the
function until the full control flow is translated. Then keep advancing through
the whole-game backlog; matching-DOL work and whole-game readable recovery
remain incomplete.

## Files changed since the baseline in this increment

- `research/app_process_candidates.cpp`
- `tools/verify_app_process_preamble.py`
- `tools/build_original.py`
- `build/research/app_process_candidates.o`
- `build/research/app_process_preamble.elf`
- `build/research/app_process_preamble.ld`
- `build/research/app-process-preamble-verification.json`
- `build/original-build/original_recovered_all.o`
- `build/original-build/original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint

`BASELINE_MANIFEST.json` is unchanged. The workspace does not expose Git
metadata in this checkout, so no Git diff is available; this relative-path list
records the changes made in this increment.
