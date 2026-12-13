# Whole-game decompilation checkpoint — 2026-10-18

The assignment remains active. This checkpoint records the current inventory,
one refreshed differential result, build integration, and continuation work.

## Current coverage

`tools/build_full_game_inventory.py` reports 2,375 routines: 1,343 reconstructed
and verified (260,192 code bytes; 239,776 game-specific bytes, or 31.07% of
the 771,668-byte game-code denominator), 677 assembly fallbacks (499,932
bytes), and 355 SDK/runtime routines (172,972 bytes). Total code is 965,056
bytes, of which 193,388 bytes are cataloged as SDK/runtime and 771,668 bytes as
game-specific. The global function inventory does not include 31,960 bytes of
unlabeled code spans in the merged audit; this is not readable-source coverage.
Axis A (matching original DOL) and full Axis B (readable whole-game recovery)
are both unfinished.

## Verified increment and integration

`func_800292E8` (`0x800292E8`, 560 bytes) initializes the main game-global
object and its owned allocations. The fresh run of
`tools/verify_game_global_initialize.py` passed one full-path differential case:
43 dependency calls, including 13 deterministic allocation calls; the test
compared the full 0x2D900-byte root object and 0x80000 bytes of owned heap.
External constructors and helpers were replaced by identical recorders on both
sides, so their internals are outside the claim. The routine was already counted
as verified before this turn; coverage totals therefore do not increase.

Added `research/game_global_initialize_candidates.cpp` to the source list in
`tools/build_original.py`. The rebuilt all-recovered-modules bundle compiled
105 sources and produced a relocatable object. This is build integration for the
research candidate bundle, not proof that the legacy DOL linker consumes the
candidate or that the output matches the original executable.

Commands run from the repository root:

```powershell
& 'C:\Users\USER\Documents\Codex\2026-10-08\inside-z-emulators-i-have-tom\.venv\Scripts\python.exe' tools\verify_game_global_initialize.py
& 'C:\Users\USER\Documents\Codex\2026-10-08\inside-z-emulators-i-have-tom\.venv\Scripts\python.exe' tools\build_original.py
& 'C:\Users\USER\Documents\Codex\2026-10-08\inside-z-emulators-i-have-tom\.venv\Scripts\python.exe' tools\build_full_game_inventory.py
& 'C:\Users\USER\Documents\Codex\2026-10-08\inside-z-emulators-i-have-tom\.venv\Scripts\python.exe' tools\reconcile_decomp_progress.py
```

## Evidence hashes

| Artifact | SHA-256 |
| --- | --- |
| `baserom.dol` | `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14` |
| `research/game_global_initialize_candidates.cpp` | `601634a3834a78edd8cf5c59e2664cdd29f440853acd5ae68f6d000005f8cfaa` |
| `tools/verify_game_global_initialize.py` | `da32670690cdf367c89f7ebfb4dfe4adcfc6e1dfebba576aea5040e77efa1729` |
| `build/research/game_global_initialize.elf` | `b89638eb6a62d393c2dbc96a8c944615025fd39fc2dafcab5193d8e17a920c7f` |
| `build/original-build/original_recovered_all.o` | `c3c571131e12e094cbd15fff562bd3bb0ecc4423e80601c9e62f1845ab4681ae` |

The target identity remains GameCube GTJE5L revision 0, DOL SHA-1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. A full matching DOL was not
produced. `ngccc.exe`, `mwldeppc.exe`, and `powerpc-eabi-as` were not found in
PATH. `compiler/README.md` describes the local compiler-folder entry as an
edited CodeWarrior 1.3.2 workaround for rodata pooling; that is not evidence of
the compatible legacy toolchain required for the original matching build.

## Files relative to `BASELINE_MANIFEST.json`

This workspace has no Git metadata, so `git status` is unavailable. `BASELINE_MANIFEST.json` was not modified. This turn changed:

- `tools/build_original.py` — added the global-initializer candidate to the
  modern relocatable bundle.
- `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt` — added current checkpoint state.
- `research/FULL_GAME_PROGRESS.json` and `.md` — regenerated from verification
  reports and the DOL inventory.
- `research/MERGED_DECOMP_PROGRESS.json` and `.md` — refreshed reconciliation.
- `research/WHOLE_GAME_CHECKPOINT_2026-10-18.md` — this evidence record.

These files already differed from the manifest before this turn and were left
untouched: `asm/text_0x80009f44.s`, `asm/text_0x8001009c.s`,
`asm/text_0x800a3b3c.s`, `asm/gx/GXAttr.s`, `asm/gx/GXFrameBuf.s`,
`asm/gx/GXLight.s`, `include/classes.h`, `include/functions.h`,
`include/types.h`, `tools/ppc_harness.py`, and `tools/requirements-research.txt`.

## Continuation

The assignment still requires broad readable recovery and behavioral checks.
Next, work through a bounded high-value portion of `APP_Process` at
`0x8000D8D4`, plus the collision-data and player-movement callers in the
assignment's dependency order. Keep research candidates, integrated C/C++,
assembly fallbacks, and exact-body matches distinct in future inventory
reporting.
