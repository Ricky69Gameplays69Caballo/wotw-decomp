# Whole-game checkpoint 245 — composed renderer allocator and release path

This checkpoint advances the original-game whole-decompilation goal described in `FULL_GAME_TASK.txt`. The user request is to read the attached goal prompt and continue decompiling the whole Tom and Jerry game; the prompt supplies task scope and workflow requirements, while this checkpoint records current evidence rather than changing that objective.

The `func_800C4790` event texture-binding path now composes `func_800C4D5C`, allocator `func_800C4FBC`, release `func_800C4E58`, cleanup helpers `func_800C4CF0` / `func_800C6C00`, renderer reset helpers `func_800C51CC` / `func_800C5480`, and candidate renderer routines `func_800CCC90`, `func_800CCA64`, `func_800CCE48`, and `func_800CCB84`. It passed 212 pristine-DOL differential cases. The full-table fixtures exercise allocator success and failure, table identity match/miss, odd/even secondary handles, and missing live resource state. The comparison covers ordered calls, return/ABI state and all seeded renderer records, registry entries, render state/table, key map, image and resource memory. Separate direct checks cover 10 CCA64 modes and 32 CCE48 copy fixtures. Only loggers C0460/C03A8, renderer stop C44A8, and OS interrupt transitions are intercepted at equivalent call boundaries.

The verifier's report is bound to all compiled candidate sources, linker script, verifier, ELF/object and pristine DOL hashes. The original-source relocatable build succeeded; inventory refresh and 13-input reconciliation succeeded. Current inventory: 1,466/2,385 functions verified; 288,680 total verified bytes (including SDK/runtime); 268,264/771,668 game-specific bytes (34.7642%); 564 assembly fallbacks (471,440 bytes); 355 SDK/runtime functions (172,972 bytes). These are partial coverage figures. The original executable is not a matching DOL, and no boot/play validation was performed. Whole-game decompilation remains in progress.

## Evidence hashes

- `research/func_800C4790_candidates.ld`: `753357480036b23ee7b17a530396f9126a6383eb9bb948179a90a7a1acdefaa0`
- `tools/verify_func_800C4790.py`: `f40966a236c3eed3d8394b925d1b0c723e4c1b184f1a1794408eddad11d71020`
- `research/func_800C4FBC_candidates.cpp`: `616cdf01183464b73ed9e1d5c05ad06bbb68410fdf7d677a4c8799be2a4f7b37`
- `research/func_800C4E58_candidates.cpp`: `a18988bda57c31715e08c77a044019d24351b497f845f5974cbb4cbfc7325b72`
- `research/func_800C4CF0_candidates.cpp`: `f522a4912c7f1a06d0aa96122775cdf657913e2a0dcf2642b51e7116b6136af0`
- `research/func_800C6C00_candidates.cpp`: `7dace685494e4d0baf59ef89319a575d931d7f3f0fedc363bd8491849f2797cd`
- `research/func_800C51CC_candidates.cpp`: `4389e122c0cadb59efc57c7fa744049a0cd9dd6fa342c75105c9e91e951d3878`
- `research/func_800C5480_candidates.cpp`: `0d51df3250d5c9ea42f81a622e687c8d8c2289c93f71911b14a39480909e5899`
- `build/research/func-800C4790-verification.json`: `9b7a84ce9dff35adb79ff378a459b3fac85e0c8c89fdf4fc64eae919aaef4ca0`
- `build/original-build/original_recovered_all.o`: `15c4b4d01d5183988f5f56534ff672ffeaa4c00d7ac2acb5ad142ba5053956bf`
- `build/original-build/original_build_manifest.json`: `69e339fe73715259febc11b1059f0d30e4b55fc9067e6d16309b43be1ed78244`
- `research/FULL_GAME_PROGRESS.json`: `54732702b69004ec3f9afd37153c35f651c8dbe23bac7f16fafa7753b387f28b`
- `research/MERGED_DECOMP_PROGRESS.json`: `65641306b87fbb8eb525371eac550714dd541836c0a0641237b8cba5a6c56805`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: GTJE5L rev 0 SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Next work

Run a composed `func_800C316C` resource-format path through `func_800BD8D0` using realistic resource fixtures, then shift to high-value gaps in other game systems and the original DOL/data layout. Preserve separate reporting for readable C/C++ recovery and matching-build progress.
