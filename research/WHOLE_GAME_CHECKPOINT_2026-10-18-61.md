# Whole-game decompilation checkpoint — 2026-10-18 PSR retrace synchronization

## Recovered implementation

Replaced the assembly fallback for `func_800B849C` (`0x800B849C`, 60 bytes) with readable C++ in `research/engine_io_candidates.cpp`. The routine performs five repetitions of `VIWaitForRetrace`, `GXDrawDone`, and `VIWaitForRetrace`. Both calls remain explicit Nintendo SDK dependencies.

`tools/verify_psr_retrace_drain.py` executed the original DOL body and independently compiled candidate. Their ordered 15-call traces, final stack pointer, link register, and seeded nonvolatile GPRs matched. The report uses return-only service doubles, so it verifies game-owned ordering/count and ABI behavior, not SDK internals or real hardware timing. The existing `PSR_BeforeMemoryFree` wrapper differential was expanded to exercise the recovered loop through its caller. Five other reports bound to the shared `engine_io_candidates.cpp` were rerun and passed: resource cache lookup, resource I/O wrappers, resource list predicate, short assembly helpers (53 byte-exact bodies), and tokenizer. The legacy gameplay audit was refreshed as well: 1,203 diagnostic comparisons across 686 functions and 45 completed batches, with no completion credit assigned to that broader audit.

## Build and whole-game status

`tools/build_original.py` succeeded with 112 source modules, including the changed candidate. The artifact is a relocatable object bundle, not a matching or runnable DOL. Reconciliation passed all 13 inputs.

Current inventory: 2,379 routines; 1,349 verified routines covering 245,108 game-specific bytes (31.76% of the 771,668-byte game-code denominator); 5 unverified candidates (3,636 bytes); 670 assembly fallbacks (490,960 bytes); 355 SDK/runtime routines (172,972 bytes). Verified total-code coverage is 27.51% when the 20,416 verified SDK bytes are included. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. No boot/play check was performed. Whole-game readable recovery and instruction matching remain incomplete.

## Refreshed progress and continuation

- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `build/research/psr-retrace-drain-verification.json`
- `build/research/vector-helper-wrappers-verification.json`
- `build/research/merged-gameplay-audit.json` (diagnostic only; no completion credit)
- Five source-hash-bound reports listed above
- Original relocatable build: `build/original-build/original_build_manifest.json`

Next, continue unresolved PSR and renderer functions as dependencies allow, while advancing other game systems. In particular, test type 6 and navigation acceptance/rejection for `func_8004AE64`, and continue the enclosing `func_8004AFAC` after `0x8004B59C`. Keep C recovery and original binary matching as separate progress axes.

## Changed source and tool hashes

- `research/engine_io_candidates.cpp`: `6103f4cbaeb91ae82e71425a7f588906d62e7067e89fc4db6c1d9020ab530388`
- `tools/verify_psr_retrace_drain.py`: `f9afbc3aa5fcd03a4331050e8858ff23f3d71c00b6ef938a340d51509cffb4ba`
- `tools/verify_vector_helper_wrappers.py`: `ee1369970ebe442576b3cdf29d0a3a1ec0b1e8efb179fec046f1a631f62cfc08`
- `tools/build_full_game_inventory.py`: `a59052c2d2409a302b60eae517c554dc5d5c6436be7fbf05b1857d408a3629b0`
- `research/FULL_GAME_PROGRESS.json`: `7f182cdcab65fa935739ff8c4f5a75f5cc68c97dad72a60ae1b9a39281142322`

The changes are additive against the preserved 2026-10-15 baseline; `BASELINE_MANIFEST.json` itself was not modified.
