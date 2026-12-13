# Whole-game decompilation checkpoint — 2026-10-18 verified audio and float helpers

## This increment

Refreshed and confirmed two source recoveries that were present but not both credited in the latest inventory:

- `func_80082518` (52 bytes), readable C++ that combines the magnitude of the first float with the sign bit of the second. `tools/verify_math_float_sign_copy.py` passed 24 pristine-DOL comparisons across signed zero, positive and negative finite values, and infinities. The report binds the DOL, candidate source, verifier/harness and ELF.
- `musunk_FUN_8007c2f0` (36 bytes), audio-handle release/refcount helper. `tools/verify_audio_handle_refcount.py` passed 3 release cases and 4 retain cases for the paired helper. The refreshed report binds source, verifier/harness and ELF.

## Integrated state

The original-source build succeeded with 113 source modules and emits a relocatable object, not a matching DOL. The full inventory now reports 2,379 functions, 1,353 verified (including 20,416 SDK bytes), 245,736 game-specific bytes at 31.8448%, 668 assembly fallbacks (490,420 bytes), and 355 SDK/runtime routines (172,972 bytes). Exact verified game-byte and total-byte counts are in `research/FULL_GAME_PROGRESS.json`.

Reconciliation checked 13 inputs and reports 31.8448% verified coverage. No boot or gameplay validation was performed. The original DOL remains SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. `BASELINE_MANIFEST.json` is preserved. Full readable game recovery and the matching DOL remain incomplete.

## Evidence files

- `build/research/math-float-sign-copy-verification.json`
- `build/research/audio-handle-refcount-verification.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `build/original-build/original_build_manifest.json`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`

## Next work

Continue across the broad executable scope. Prioritize the unresolved arena technical-data sections and collision loaders, main loop/gameplay initialization, player movement/combat and battle lifecycle, then frontend progression, remaining arena events, audio/presentation and SDK/runtime. Investigate the unverified Beach event state and renderer candidates with enough dependency behavior to support full-function claims. Keep whole-function credit separate from path-level tests and assembly-backed matches. Refresh `NEXT_STEPS.txt` after each substantial increment.

## Evidence hashes

- `research/math_float_bits_candidates.cpp`: `64a15621daa27c8bba40befe6b796b5093a6711137c9f48807fee45f4445fd08`
- `tools/verify_math_float_sign_copy.py`: `f50f12ff4e41fd8e250952469b82e94b735723e5158b58d17e87bc377eeee037`
- `build/research/math-float-sign-copy-verification.json`: `b1adf837ebdfe9602cd95ae545c2a71a2e3c2f973282c505486f9366a5ee42de`
- `research/player_candidates.cpp`: `e73add6747e1386231a12918acf7881f3b9771f1d7bf7b7be41fd72b339b584f`
- `tools/verify_audio_handle_refcount.py`: `aec5fb7434a88cd49f8b40351ddbd94660bd56d024f4bb28e525f370d2edd434`
- `build/research/audio-handle-refcount-verification.json`: `edd70d4356eab057a0ac957893d126f0de5a66431e04feb396911a8f11656849`
- `tools/build_original.py`: `13c4b2dc5342a9cafb829eb006b873d5898c871bd6a12f7fe3d61e8057cc6a29`
- `build/original-build/original_build_manifest.json`: `d334b845e2499684478ce53e0b132dfac7066e982679c034523bdaf9d406fe4e`
- `research/FULL_GAME_PROGRESS.json`: `0ef921a89b2708385a55a9d31c4ed4a0e71dea9411360f2106cf8899bad0a491`
- `research/MERGED_DECOMP_PROGRESS.json`: `da88a3083af4df42779c0b04f1ab663197a73ac4909a1a748a6fe39b1ccaf63b`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`