# Whole-game decompilation checkpoint — 2026-10-18 (follow-on)

The full objective remains active. This checkpoint records one new readable
recovery integrated in the research source build, fresh hash-bound verification,
and updated whole-game accounting.

## New recovered routine

Recovered `PSR_SetProjectionMatrices` at `0x800B879C` (320 bytes) in
`research/engine_candidates.cpp`. This PSR renderer function selects
perspective or orthographic matrix construction, updates projection globals,
transposes the result, and writes the active matrix scalars used by the GX/PSR
path. It is called from the original `APP_Process` state path at `0x8000DCF8`
and from two additional original DOL sites.

`research/engine_batch_20.json` registers the original address and byte span.
`tools/verify_engine.py` executes the pristine DOL on the reference side and
the newly compiled C++ candidate on the candidate side. The full renderer suite
passed: 276 functions, 58,945 calls, 0 register/RAM/MMIO/callback/MSR mismatch
counters. Six new cases cover modes 0, 1, 2, and 3, both projection flags, and
finite nondegenerate clipping values. The projection entry path also executes
the original DOL implementations of `func_800B8524`, `func_800B75B4`, and
`func_800BC040` on both sides. Their internals are dependencies, not part of the
new readable-source claim. Tests initialize the matrix target at `0x801F9330`
and its input fixture at `BASE+0x428` / `BASE+0x438` to model the renderer state
the unmodified helper expects.

The first two candidate runs exposed (1) an unset projection fixture pointer,
(2) two incorrect matrix field indices, and (3) a wrong float constant/register
ordering. The verifier now passes after fixing those conditions. Those failed
runs are not counted as verification evidence.

## Build and whole-game accounting

`tools/build_original.py` succeeds with 105 source modules and includes the
updated `research/engine_candidates.cpp`. The resulting object is relocatable;
it is not a final executable or a matching DOL.

Fresh inventory from `tools/build_full_game_inventory.py`:

- 2,375 cataloged routines.
- 1,344 reconstructed and verified, 260,512 code bytes total.
- 240,096 / 771,668 game-specific code bytes (31.11%).
- 20,416 / 193,388 SDK/runtime code bytes verified; 355 SDK/runtime routines
  and 172,972 SDK/runtime bytes remain cataloged.
- 676 assembly fallbacks, 499,612 bytes.
- 0 current unverified reconstruction reports; this is not whole-game completion.
- Axis A (matching DOL) and full Axis B (readable recovery across every system)
  remain unfinished.

Changing `research/engine.ld` invalidated prior reports that hash that linker
map. After the linker map stabilized, I reran and passed:
`verify_file_server_stubs.py`, `verify_four_byte_routines.py`,
`verify_math_float_sign_copy.py`, `verify_psr_bad_reader.py`,
`verify_renderer_shadow_wrapper.py`, and `verify_vector_helper_wrappers.py`.
Other reports already stale from earlier workspace changes remain excluded by
the inventory's hash validation and are not counted as verified.

Commands run from the repository root:

```powershell
& 'C:\Users\USER\Documents\Codex\2026-10-08\inside-z-emulators-i-have-tom\.venv\Scripts\python.exe' tools\verify_engine.py
& 'C:\Users\USER\Documents\Codex\2026-10-08\inside-z-emulators-i-have-tom\.venv\Scripts\python.exe' tools\build_original.py
& 'C:\Users\USER\Documents\Codex\2026-10-08\inside-z-emulators-i-have-tom\.venv\Scripts\python.exe' tools\build_full_game_inventory.py
& 'C:\Users\USER\Documents\Codex\2026-10-08\inside-z-emulators-i-have-tom\.venv\Scripts\python.exe' tools\reconcile_decomp_progress.py
```

## Evidence hashes

Target: GTJE5L revision 0; DOL SHA-1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

| Artifact | SHA-256 |
| --- | --- |
| `baserom.dol` | `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14` |
| `research/engine_candidates.cpp` | `60df9c205747029cbe7e2f0ebbf729386261dd3c146efee83991a0d9d505b08d` |
| `research/engine.ld` | `efdafd90af5e5f96368f7f16bccffcee128311f2e141cf84dc42cb9a60ba685d` |
| `research/engine_batch_20.json` | `17ee4dba30703fd6ef5f4fda46601f2a208502acb94744fe57835bb9dc9cf3c3` |
| `tools/verify_engine.py` | `476824c72507d93c2d5dd9758bbeb00178ae220e2817e7c1939b660a098c2bcb` |
| `build/research/engine_candidates.elf` | `2c9cc6db810598bb50e7f13381a967533c9a1675443ada135508f85032ef3085` |
| `build/research/engine-verification.json` | `977b5b67b6a47cd5a4836f7a28e6eb34cd1cacb43eb2e10a5f6d2ed480a58a11` |
| `build/original-build/original_recovered_all.o` | `9f24db0245391420a015dae84e0bbe4e79b527ce173c27f2d6fd15c66f8b8faa` |
| `research/FULL_GAME_PROGRESS.json` | `bef4ecb159ec521a2a00c7f340abd979e3f805af160a415aefa82a76934f69ce` |

## Baseline changes and continuation

`BASELINE_MANIFEST.json` was preserved. The files changed for this increment are
`research/engine_candidates.cpp`, `research/engine.ld`,
`research/engine_batch_20.json`, and `tools/verify_engine.py`. Progress and
checkpoint files were refreshed. The repository has no Git metadata, so the
baseline manifest and listed file paths are the available change record.

Follow-on attempt (same date): a readable `func_800B8524` candidate was
explored but did not pass the pristine-DOL differential check, so its body,
registry entry, and extra verifier cases were removed. The engine verifier was
rerun and passes at 276 functions / 58,945 calls; the original-source bundle
was rebuilt successfully with 105 modules; the canonical inventory and
reconciliation were refreshed at 1,344 verified routines / 31.11% game-code
coverage. The six linker-map-dependent verification reports were rerun and
pass. No coverage is claimed for `func_800B8524`, which remains an assembly
fallback. Hashes above reflect the post-attempt source, candidate ELF, verifier
report, and rebuilt object.

Next target: recover `func_800B8524` at `0x800B8524` (632 bytes), which performs
the shared projection-parameter and render-matrix preparation used immediately
before the new routine's mode dispatch. Then continue through the surrounding
`APP_Process` state machine and the higher-level player/world collision callers.
