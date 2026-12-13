# Whole-game decompilation checkpoint — 2026-10-18 heap reset recovery

## APP_ResetMemHeap recovery

Replaced the 60-byte inline-assembly `APP_ResetMemHeap__Fv` at `0x8000F3DC`
with readable C++ in `research/app_heap_candidates.cpp`. The routine brackets
the heap-cursor clear at `0x800FCCA4` with `PSR_BeforeMemoryFree` and
`PSR_AfterMemoryFree`, then initializes the special-effects pool with
`(0x34, 0x64)`.

`tools/verify_app_reset_heap.py` passes three pristine-DOL differential cases
with zero, patterned, and all-ones initial cursors. It checks the cursor becomes
zero, the full dependency order and arguments, and restoration of the stack
pointer. The three external PSR functions are deterministic return-only doubles;
their internals are outside this routine's verification claim. The verifier is
bound to DOL SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`, the candidate
source, verifier, linker script and ELF hash.

Removed the former inline-assembly body from `research/engine_io_candidates.cpp`
and excluded this routine from `tools/verify_short_asm_helpers.py` and
`research/short_wrapper.ld`. The current short-helper report now checks its
remaining 53 functions; this heap-reset routine is verified by the separate
behavioral report. Other hash-bound suites that included `engine_io_candidates`
were refreshed after its source changed: resource cache lookup, resource I/O,
resource list predicate, tokenizer and vector helper wrappers.

## Original-source build and current inventory

Added `research/app_heap_candidates.cpp` to `tools/build_original.py` and the
candidate inventory. The original-source relocatable bundle builds with 108
source modules and 109 object artifacts including the aggregate. The aggregate
is 1,595,440 bytes. It remains a relocatable research build, not a matching DOL.

Fresh inventory: 2,375 routines; 1,341 verified / 261,548 code bytes; 241,132 /
771,668 game-specific bytes (31.25%); 20,416 / 193,388 SDK/runtime code bytes;
6 unverified candidates / 1,852 bytes; 673 assembly fallbacks / 496,724 bytes;
and 355 SDK/runtime routines / 172,972 bytes. Five source-hash-bound suites
were rerun after changing the shared engine I/O candidate module; this refresh
restores currently justified verification credit. `tools/reconcile_decomp_progress.py`
also completed. The whole-game readable recovery and matching-DOL axes remain
unfinished.

## Evidence hashes

| Artifact | SHA-256 |
| --- | --- |
| `research/app_heap_candidates.cpp` | `bf429004e390b7c728e6a98b90fde5bed6259cf37100713d801859a101916b51` |
| `research/engine_io_candidates.cpp` | `0f88a4588770641ce6466bb696e4eafef59308fa85980a250a43ac38faa80c6e` |
| `tools/verify_app_reset_heap.py` | `e15b211f57d2baa0a7ef3c234a088ceb0ac2f4d61ba4a59cb815f886cabe1e76` |
| `tools/verify_short_asm_helpers.py` | `295ba2a5aed41422155229796c6b681c0a5c723c15e6e8825cbce4234d7348dc` |
| `build/research/app_heap_candidates.o` | `74603d92a0d6ed7a65ba3cfde9cec3cb399177cccc2c07c30235e20cbc7f64d6` |
| `build/research/app_heap_candidates.elf` | `9361fc74c0a865e0581b4389e69c0656769d513c9af5cb194d5ed310cb4d15b8` |
| `build/research/app-reset-heap-verification.json` | `40371091bb0bf8f40d82c71291316f393647d20f4d22ada0adbd489caedadae1` |
| `build/research/short-asm-helpers-verification.json` | `40ac5cb03daa344761a7f357f38abe14fa725614ac3055c8ebebe8cff7facc04` |
| `build/research/resource-cache-lookup-verification.json` | `2634dd69e0c9ccfd33082d5f81e327ff9a998cd57836d8da924af0c27f999e78` |
| `build/research/resource-io-wrappers-verification.json` | `0aadb87dc6253bc2410b147e922c5336effb882bca717fe24204c5cfec5d8d25` |
| `build/research/resource-list-predicate-verification.json` | `6a7a8649d2a0ce648dcd27e72cb4ddf61ee619ff78e1abd9a78987fdb580cfbd` |
| `build/research/tokenizer-verification.json` | `79fa3de2477b1686d46551f34ed9912df433592c9849bc8915709048f2d80163` |
| `build/research/vector-helper-wrappers-verification.json` | `089f877852e4ed064449041cd5c6a725366aaeffeb18d13f4d54977af6de122c` |
| `build/original-build/original_recovered_all.o` | `d66cdff3a3aa7b76b309c783c0f09e1da9e4ef47d38584a253488f44183ef836` |
| `build/original-build/original_build_manifest.json` | `9c19b1a83e03c6061bea9ad0de869f73cabcd8eedc40f11bb541b527c14eafce` |
| `research/FULL_GAME_PROGRESS.json` | `2e0c8c77c13c0cbfde062754aa57c636d8091350a6cbb953b80a6f964d4fff83` |
| `research/FULL_GAME_PROGRESS.md` | `008b5436d5319fa1262a5b63f0e46651ac8c7424f946fcf83bcb64f7727b78dc` |
| `BASELINE_MANIFEST.json` | `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` |

`BASELINE_MANIFEST.json` is unchanged. No PC-port files or proprietary assets
were modified.

## Changed source and research files

- Added `research/app_heap_candidates.cpp` and
  `tools/verify_app_reset_heap.py`.
- Updated `research/engine_io_candidates.cpp`,
  `tools/verify_short_asm_helpers.py`, and `research/short_wrapper.ld` to move
  this function from the inline-assembly byte-match set to readable C++ with
  behavioral verification.
- Updated `tools/build_original.py` and `tools/build_full_game_inventory.py`.
- Refreshed five source-dependent verification reports and
  `research/FULL_GAME_PROGRESS.*` plus `research/MERGED_DECOMP_PROGRESS.*`.
- Updated `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt`; added this checkpoint.
- Build objects, ELF files and verification JSON remain under `build/`.

## Next work

Resume `APP_Process__Fv` at `0x8000D8D4` (6,204 bytes), the frame-level
application state machine. Its common prefix updates frame services and
dispatches states 0–8; loading transitions call already recovered routines
such as `APP_ResetMemHeap`, `LoadData__9CFrontEndUc`, and
`TIME_UpdateGameFrameCounter__Fv`. Recover and verify the main processor across
its states in bounded source development, integrating the complete routine
when ready. Then continue across gameplay, collision/movement, player/combat,
world, frontend, audio and runtime systems. Do not treat this checkpoint as
whole-game completion.
