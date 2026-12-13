# Whole-game checkpoint 265 — PSR geometry-name lookup

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery

Reconstructed the complete 188-byte `PSR_ReturnGeometryFromID` routine at `0x800B6CC8` as readable C in `research/psr_geometry_lookup_candidate.cpp`. It packs the four-byte name with the DOL's signed-byte semantics, searches the geometry table using 0x9C-byte records, returns the matching index, and emits the original missing-name diagnostic on a miss.

The two diagnostic dependencies, `func_80082BC4` and `OSReport`, are intercepted identically in both runs. The verifier checks copy length/content and report format/message. Their internals are not included in this function's recovery claim.

## Verification

`tools/verify_psr_geometry_lookup.py` compared candidate and pristine DOL in **624 cases**: zero and varied table sizes, hits at multiple indices, misses, ASCII and high-bit signed-byte names, and randomized keys. Context/table state, return, diagnostic calls/content, callee-saved GPR/FPR, and stack/global registers matched. Result: **PASS**, `build/research/psr-geometry-lookup-verification.json`.

Report SHA-256: `40148C9D602124357DD078EF77EE1FB8883761798B43C5A7546364B13E747BC7`.  
Candidate source SHA-256: `BE94F2CC8C3FAD8C15DD0C0AD7958F496C67DA8B5D06456A2F3B9B563F8D55EA`.  
Linker SHA-256: `855ED5F739C243547ECFA1CE4EBF309A1C942FFF79EE7612103A311349536D22`.  
Verifier SHA-256: `05174689AE609033B44BCAB1260E693DDFB9F1D391BBC95976FEF5413EB5A8D2`.  
Candidate ELF SHA-256: `C7E7DB7F03857F3F9974F08274108F76EB210DE1C96D1B9E1B472D677F1CC673`.

## Build and inventory

Integrated into the original-source relocatable bundle. Build succeeds with **214 source modules**; object SHA-256: `00A4436704293223E67387B7D9FA7081301E6FEFA98E7E5059A91CE3461EA8CF`; build manifest SHA-256: `00191935F1F85D479A416AFF202C628E4A1C4472EF8BFA55F8A929CA992A9FEC`. Inventory refresh and 13-input reconciliation pass.

Inventory increased by one routine and 188 bytes to **1,482/2,385** verified routines, **293,684** verified bytes including 20,416 SDK/runtime bytes, and **273,268/771,668** game-specific bytes (**35.4126%**). Assembly fallback is now 548 routines / 466,436 bytes. SDK/runtime remains 355 routines / 172,972 bytes.

The kitchen renderer verifier was refreshed after the inventory tool changed and passes 1,536 cases. The full DOL remains nonmatching; no boot or gameplay validation was performed. `BASELINE_MANIFEST.json` is preserved. Workspace is not a Git checkout.

## Changed paths

- `research/psr_geometry_lookup_candidate.cpp`
- `research/psr_geometry_lookup_candidate.ld`
- `tools/verify_psr_geometry_lookup.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/psr_geometry_lookup_candidate.o` and `.elf`
- `build/research/psr-geometry-lookup-verification.json`
- `build/research/kitchen-render-verification.json` (refreshed)
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `WORKSPACE_STATUS.txt`
- `NEXT_STEPS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-265.md`

## Continuation

The whole-game objective remains unfinished. This lookup is a shared renderer dependency and can now be composed into geometry-loading and arena paths. Continue recovering the rest of `Process__10CKitchenSE`, then broaden arena, player/combat, battle, engine/bootstrap, frontend, audio, SDK/runtime, data-layout, and linker coverage. Keep readable C recovery and full-binary matching as separate completion axes.
