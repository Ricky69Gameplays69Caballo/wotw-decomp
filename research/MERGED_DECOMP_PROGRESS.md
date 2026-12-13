# Consolidated decompilation progress — 2026-10-17

Canonical source folder: `C:\Users\USER\Documents\Codex\2026-10-08\inside-z-emulators-i-have-tom\decomp-ai-workspace\wotwdecomp`.

## Merge result

The other AI, Gemini and this chat edited the same decomp workspace. Their existing shared player, environment, frontend and engine modules remain together. Candidate definitions in the primary PC-port research folder, its imported snapshots, the maps workspace and scratch batches 34–36 were compared with the active sources; none remain missing. Distinct historical input files are preserved under `build\merge-snapshots\20261017-140308/other-inputs`, with paths and hashes in the JSON report. This is a source-definition audit; alternative implementations are preserved for reference, not declared semantically identical.

The canonical `src/`, `asm/` and `include/` trees also retain 16 file changes relative to the PC-port clone: collision/math C source, assembly function-boundary labels and type/API headers. These source-tree changes are recorded by path and SHA-256 in the JSON audit. They do not receive verified byte credit unless covered by the compiled, hash-bound inventory suites below.

- Integrated ten missing definitions from `scratch/test_batch36_candidates.cpp` into `research/environment_batch08_candidates.cpp`; preserved six existing overlapping environment implementations.
- Added the module to both the combined build and standalone gameplay verifier, and to the source inventory.
- Corrected `func_8002AB78` to copy all 64 matrix bytes, matching the original assembly at 0x8002AC70–0x8002AD48. The expanded batch's matrix comparison now passes.
- Preserved all original shared source inputs before editing: `build\merge-snapshots\20261017-140308`.
- Recovered `func_800AE230`, the 32-byte BAD-parser forwarding wrapper, in `research/engine_io_candidates.cpp`; its compiled body exactly matches the pristine DOL when linked at its original address.
- Reconstructed `PSR_ReadBAD`, `PSR_ReadGDS` and `func_800B26C4` as C wrappers; four hash-bound differential cases per entry match parser arguments, cleared flags, forwarded modes, returned registers and stack restoration.
- Reconstructed `PSR_ClipAndAddObjectToRenderListAsProjectedShadowReceiver` as a C render-list wrapper; four DOL comparisons confirm all pointer and flag arguments are forwarded unchanged.
- Recovered `func_800BAE58` as a direct PowerPC thunk; its complete 32-byte compiled body matches the pristine DOL at its original address.
- Recovered `func_8008E940` and `func_8008E960`, the nested fatal-halt wrappers; both complete 32-byte bodies match the pristine DOL byte for byte.
- Recovered `__init_user` as the startup constructor-dispatch thunk; its complete 32-byte body matches the pristine DOL byte for byte.
- Made progress ingestion reject stale source/harness hashes and zero-call evidence. Reconciled aliases and seven missing entry boundaries, and removed an overlapping 68-byte span from the inventory. Unverified candidates are now visible in the summary.
- Added five DSP helper implementations (`func_8007FAE0`, `func_8007FB08`, `func_8007FB5C`, `func_8007FB90`, and `func_8007FBCC`) to a source module and rebuilt the combined relocatable PowerPC object. The two neighboring helpers `func_8007FAB4` and `func_8007FACC` were already present and were retained there.
- Added two ARAM status helpers (`func_8007DB3C`, 24 bytes; `func_8007DB54`, 20 bytes). The inventory now bounds `func_8007DB54` at its return and accounts for the following 768-byte assembly region separately.
- Added hash-bound DOL differential checks for `func_8007C24C` and `musunk_FUN_8007c2f0` (audio event handle retain/release, seven cases), `func_800D04EC` (list insertion, four cases), and `__OSSyncSram` (four global-status values). Their reports bind the candidate, verifier and compiled player ELF to the pristine DOL.
- Added 13 MMIO-verified audio helpers, including ARAM status, DSP acknowledge/arm, DSP word transfer, DMA-address submission and response reads. All 54 finite status/flag/response cases match pristine DOL execution under modeled MMIO; asynchronous device timing remains outside the fixture.
- Added three OS register helpers (`OSGetStackPointer`, `PPCMtl2cr`, `PPCSync`) using explicit PowerPC instructions and corrected the public OS stack-pointer return type in the candidate source.
- Reconstructed `__OSUnlockSram` and `__OSUnlockSramEx` as wrappers around the shared SRAM unlock routine, with mode values 0 and 0x14; both 36-byte linked bodies match the pristine DOL exactly.
- Recovered `func_80085E14` as an audio-state forwarding wrapper; its 36-byte PowerPC body matches the pristine DOL exactly.
- Recovered `func_800808B4` as a HID0 value-write and instruction-sync routine; its 36-byte PowerPC body matches the pristine DOL exactly.
- Reconstructed `func_800926E4` as a controller-type query/decoder wrapper; the compiled C body matches the full 36-byte DOL span.
- Reconstructed `func_800CA01C` as the default-mode frontend initializer wrapper; four DOL-versus-candidate call-trace cases confirm mode zero, return propagation, preserved callee-saved GPRs and stack restoration.
- Recovered `func_80007634`, the 352-byte asynchronous stream-state step, as readable C and removed a conflicting linker alias so the candidate body is actually executed. Eight state cases (0, 1, 2, 3, 4, 5, 6 and 0xFF) now compare against the pristine DOL; stream API calls use controlled return fixtures, including a flag-sensitive check for modes 3 and 4.
- Recovered the 28-byte `func_8008EB9C` span, including its local flag-setting entry, as PowerPC instructions; its complete compiled body matches the pristine DOL byte for byte.
- Reconstructed the 28-byte `func_800ACD24` wrapper with explicit calls to the original error and halt paths; its linked body matches the pristine DOL byte for byte.
- Reworked `PPCHalt` as a naked PowerPC routine and added it to the exact-body audit; its full 20-byte body now matches the pristine DOL.
- Recovered eight small PowerPC veneers and exception stubs (4–16 bytes), including `__shr2u`, `__shr2i`, `func_8007FF50`, `func_8007FF54`, `func_800871EC`, `func_8008A390`, `__DBExceptionDestination`, and `__OSDBJump`; every compiled body matches pristine DOL bytes exactly.
- Reconstructed `func_8008BA8C` as the 24-byte exception-return sequence, restoring SRR0/SRR1 and returning with `rfi`; the compiled body matches the pristine DOL exactly.
- Fixed candidate-source scanning so whitespace cannot make it attach a function name from a later C++ line; this correctly counts each of the three new OS definitions and avoids hidden candidate spans.
- Added the missing float sign-copy helper `func_80082518` (52 bytes) to a separate candidate module. Its neighboring absolute-value helper at `0x800814C8` was already present in the player module.
- Added the exact four-byte no-op stub `func_80011460`; its adjacent stub at `func_800091C8` was already present in the player module.
- Reconstructed both in-memory resource loaders, `APP_LoadBADFromMemory__FP7PSR_BADPv` and `APP_LoadGDSFromMemory__FP7PSR_GDSPv`, with their format-specific readers sharing the recovered byte-copy callback.
- Reconstructed `func_8000C14C`, which clears the GDS structure, installs the shared memory cursor and calls the generic record reader.
- Reconstructed the disk-backed BAD and GDS wrappers, which clear their resource structures, load through the temporary-file path, call the memory-backed readers and release the temporary heap.
- Verified both disk-backed BAD/GDS wrappers with null and valid file-buffer results: path/temporary-heap arguments, cleared structure bounds, parser callback routing, unconditional heap reset and return value match the DOL.
- Recovered `func_8000C648` as an exact-length `sceRead` check and corrected the existing `func_8000C684` draft to forward its descriptor to `sceClose`.
- Differentially verified 158 short UI/player/environment field and global-state helpers plus constant and wrapper helpers across 468 cases (constant-return helpers run once), comparing memory, return values, external writes, callee-saved registers and restored stack pointers under the required `r13` small-data and FPR argument contexts. Recent additions verify structure copying, kitchen AI-info flags, carried-object classification/player-index access, flamer transitions and cleanup, generator notifications/shuffles with full RNG state/index comparisons, the 50-slot object availability count, object/camera deactivation, audio bank lookup, Start/StopMusic target behavior, `Pause__6CAudio` / `Unpause__6CAudio` ordered service calls, event query/stop forwarding, music-handle selection and stopping, frontend level sound stopping, audio float forwarding, four-slot event cleanup/state refresh/generation, disabled/valid `StartSoundFromBank__6CAudioiUc` paths, `StartLevelSound__6CAudioi` sentinel/bank/ID branches, and `StartSting__6CAudioUc`'s two active sting IDs.
- Recovered `APP_WidescreenMode__Fb`; its three projection constants were read directly from the verified original DOL at `0x800F0DB4`–`0x800F0DBC`.
- Recovered `func_8000C534` as a path-conversion wrapper that loads the transformed asset into the caller-provided buffer.
- Reconstructed `func_8000C574` with its cache lookup and disc read fallback, preserving the observed return of the byte count read.
- Verified `func_8000C574` for cache hit, failed open and full-file read: cache arguments, open flags, both seek origins, read bounds, close forwarding and return value match the DOL.
- Reconstructed `func_8000C498` with its resource-manager size query and disc-length fallback.
- Verified `func_8000C498` through cache-hit, open-failure and successful disc-length paths; the adjusted manager callback, converted path, seek mode and close forwarding match the DOL.
- Reconstructed `APP_FastLoadFromCD__FPcb`, including the resource-cache shortcut and aligned full-file buffer allocation/read path.
- Verified `APP_FastLoadFromCD__FPcb` across cache-hit, failed-open, and full-file-read cases for both heap modes. The ordinary allocator receives the original third argument value 2; the temporary-heap path receives the size and 0x40 alignment.
- Added source wrappers for `func_800BF19C` and `func_800BF1BC`, matching their direct vector-helper calls.
- Added direct PowerPC source for the missing FPSCR read/write routines (`func_80088444` and `func_80088464`); the neighboring HID2/WPAR accessors were already present in the player module.
- Converted 37 empty four-byte leaf handlers to naked `blr` bodies and compared every compiled function body byte-for-byte with the pristine DOL; hash-bound results are recorded in `build/research/four-byte-routines-verification.json`.
- Recovered 53 PowerPC register and timing helpers as naked instruction bodies and confirmed each full compiled body matches the pristine DOL exactly.
- Recovered `func_80080894` as the HID0 clear followed by `isync`.
- Recovered `PPCDisableSpeculation` as a HID0 bit update and `PPCHalt` as the original synchronization halt loop.
- Added the two PSR memory-free hooks as direct calls to their existing internal setup and restoration routines.
- Recovered the four file-server failure entries as calls to the shared fixed-message error handler returning `-1`.
- Recovered widget callbacks `func_800C7888`, `func_800C78B8` and `func_800C78D8` as source-level wrappers around their respective shared file-server error entries.
- Repaired the batch-8 differential fixtures so original and candidate helper boundaries match, environment state is initialized without overlapping scratch buffers, and the camera test stubs vector transformation consistently.
- Added hash-bound DOL-to-candidate differential verification for all seven file-server entries and widget wrappers; all return `-1` and pass the same fixed message to `OSReport` exactly once.
- Verified `func_800BF19C` and `func_800BF1BC` route three distinct pointer inputs to their respective original helper addresses; helper bodies are intercepted identically to isolate wrapper behavior.
- Verified `func_800BF40C` calls its original helper exactly once with the same register arguments in pristine DOL and compiled candidate execution.
- Reconstructed `PPCDisableSpeculation` through the verified HID0 read/write helpers and matched its helper call sequence and bit-9 argument against pristine DOL execution.
- Differentially checked `func_80082518` over 24 signed-zero, finite and infinite float32 input combinations; all raw return bits match the DOL and the sign-copy contract.
- Verified `func_8000C648` and `func_8000C684` against controlled `sceRead` and `sceClose` results, including exact-length, short-read, error and forwarded close-return cases.
- Verified `APP_GetBytesFromMemory__FPvi` against the DOL for five copy sizes, checking exact destination bounds and memory-cursor advancement.
- Verified both in-memory BAD/GDS loaders: null input leaves the cursor untouched and makes no parser call; valid input sets the cursor and forwards the structure plus byte-reader callback to the matching parser.
- Verified `func_8000C14C` against null and valid memory: the valid path clears exactly 0x30 structure bytes, sets the shared cursor and forwards the structure, callback and entry count to the generic GDS reader.
- Verified `APP_WidescreenMode__Fb` forwards four input values and the exact three original projection constants to the renderer entry point.

## How much remains

| Measure | Current result |
| --- | --- |
| Verified game-specific code | **299,184 / 771,668 bytes — 38.77%** |
| Game-specific code still needing recovery or reliable verification | **472,484 bytes — 61.23%** |
| Additional candidate source awaiting reliable verification | 0 routines / 0 bytes |
| Verified plus draft game source | 38.77% of original game-code bytes; drafts do not count as completed |
| Verified routines, including SDK helpers | 1632 / 2387 currently identified routines |
| Game routines still represented by assembly | 400 / 440,520 bytes |
| SDK/runtime still cataloged without verified recovery | 355 routines / 172,972 bytes |
| Whole-game matching DOL | Unfinished |

These percentages describe the current original-code byte inventory. They are not an estimate of time remaining or PC-port completeness. Function boundaries and SDK classifications are still being refined; 31,964 code bytes outside labeled spans receive no completion credit. Initialized data, BSS layout, original linking and a matching DOL require additional integration work.

## Validation

The 267-module PowerPC relocatable build succeeds. Current hash-bound evidence includes collision (54 functions), events (10), RNG (6), asset paths (1), frontend/audio/OSD (176 functions / 15,878 comparisons), engine (256 / 58,280), field/accessors (158 / 468), four-byte leaves (37 exact body matches), short helpers (53 exact body matches), controller wrapper (1 function / 4 DOL differential cases), frontend initializer wrapper (3 function / 6 DOL differential cases), seven file-server/widget error paths, 4 vector/PSR wrappers, 1 player wrapper, 1 HID0 update, 24 float sign-copy cases, 13 resource-I/O routines, four focused audio/list/SRAM helpers, and 13 MMIO audio helpers (54 cases). Recent source candidates outside those suites still need targeted verification.

The older merged player/environment diagnostic audit is stale for tools/build_full_game_inventory.py. Its 45 of 45 completed groups remain diagnostic-only because it does not separate patched target bodies from clean comparisons. The hash-bound player suite above is the counted evidence: it excludes patched target calls, while still using controlled dependencies and finite test paths.

The four-byte leaf audit examined 37 candidates and verified 37 by exact compiled-body comparison with pristine DOL bytes. See `build/research/four-byte-routines-verification.json`.

The hash-bound player/environment suite has **674 clean routines / 1,189 comparisons**. It checks each target's full original instruction span against the pristine DOL at comparison time and excludes **12 routines** whose original body was patched. The fixtures still use selected service doubles and cover specific paths, so this evidence does not prove untested branches or hardware timing.

No player/environment verification group failed in the latest diagnostic run.

## Next work

1. Expand player/combat coverage beyond current deterministic fixtures, especially branches and interactions that depend on live audio, renderer and hardware services.
2. Recover the remaining large assembly routines across gameplay, arenas, frontend, audio and engine systems; integrate verified research source into the original source/build layout.
3. Complete data/layout/linking/toolchain work for a matching whole-game DOL. A successful relocatable research build is not a finished game rebuild.

Machine-readable details: `research/MERGED_DECOMP_PROGRESS.json`. Full address inventory: `research/FULL_GAME_PROGRESS.json`. Diagnostic gameplay evidence: `build/research/merged-gameplay-audit.json`.
