# Whole-game checkpoint 268 — shared renderer descriptor parser

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery

Recovered `func_800B1C78` at `0x800B1C78` as readable C in `research/psr_renderer_cursor_parser_candidate.cpp` (588 bytes). The shared PSR renderer parser counts command records, allocates and links per-entry records into the deferred list when necessary, filters three command types using cursor flags, dispatches the corresponding record decoder, and selects diagnostics for rejected records. The routine also preserves its observed caller-visible return value on successful terminator paths.

## Verification

`tools/verify_psr_renderer_cursor_parser.py` compared the candidate against the pristine DOL in **660 cases**. The cases cover empty and mixed command streams, all flag combinations, existing/new queue nodes, allocation success/failure, old-tail linking, command decoder success/failure shapes, state mutations, diagnostic selection, and result/callee-saved ABI state. The allocator `func_800B1AA8` and original DOL `memset` execute in both runs. `func_800B1BE0`, `func_800B1B50`, and allocation-error helper `func_800B9E08` are controlled identically and their arguments, output mutations, and call traces are compared; their internals are outside this function's recovery claim. Result: **PASS**, `build/research/psr-renderer-cursor-parser-verification.json`.

Verification report SHA-256: `874FA36C937886BAE3492DCC10505B41EFCC4BAEDBE9A93AA34D4D8AFE560900`.  
Candidate source SHA-256: `7F6F8BF4D700C712337BAF95FA8698184DCA5FB849C1BEF30BE2BAED5A2511EE`.  
Verifier SHA-256: `DAF95D2FD43C0FEDB04969F8F1052CD0EB7F166323CF6A14676CD133B84C8740`.  
Candidate ELF SHA-256: `9FE82ECFF6F558D64A3DDA32A667FC26EB07C7DA5954943F58DF4EA2D1AC37EA`.

## Build and inventory

Added the parser source to the original-source relocatable build and verified-source inventory. `tools/build_original.py` succeeded with **217 source modules**. Aggregate object SHA-256: `2FD604F8E4C2E0BE0F46A1315D8B8FBA0B484EF0D9F9E39B5D0524404DD79475`; build manifest SHA-256: `F116A8A335CE2E552D4E52FA53F5FFF0824889714A2234ACD5A52FC25A581AAF`.

Inventory refresh and 13-input reconciliation pass. Current inventory: **1,485/2,385 routines**, **294,660** verified total code bytes including 20,416 SDK/runtime bytes, **274,244/771,668** game-specific code bytes (**35.5391%**), **545** assembly fallbacks / **465,460 bytes**, and 355 SDK/runtime routines / 172,972 bytes. Kitchen renderer verification was refreshed after the inventory-script change and passes **1,536** cases.

This is behavioral/source verification, not an exact compiled-body match. The relocatable build remains nonmatching; no boot or gameplay validation was performed. Whole-game recovery and both completion axes remain unfinished.

## Changed paths

- `research/psr_renderer_cursor_parser_candidate.cpp` and `.ld`
- `tools/verify_psr_renderer_cursor_parser.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/psr-renderer-cursor-parser-verification.json`
- `build/research/psr_renderer_cursor_parser_candidate.o` and `.elf`
- `build/research/kitchen-render-verification.json` (refreshed)
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-268.md`

## Continuation

Revalidate `func_800B1EC4` with this parser composed, then compose both cursor helpers into special-event paths. Continue with the unresolved Kitchen process state/camera/audio logic, and broaden the source recovery and verification work into other game subsystems. Keep function-level behavioral verification, exact instruction matching, and incomplete dependency internals separately accounted for.
