# Whole-game checkpoint 270 — composed renderer parser and payload decoder

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Composed verification

Added a separate composed differential for `func_800B1C78` and `func_800B1BE0`, preserving the prior parser-only report. The candidate ELF contains both maintained C++ routines. Across **340 scenarios**, the candidate parser and decoder chain matched the pristine DOL parser calling the pristine DOL decoder, with `func_800B1AA8` executing from the DOL in both runs. Fixtures cover command/flag combinations, payload copy, existing nodes, allocation failure, list tails, diagnostics, memory changes, return values, and ABI state. `memcpy`, diagnostics, and allocation error handling are modeled consistently and remain outside the helper-internal recovery claim.

Result: **PASS**, `build/research/psr-renderer-cursor-parser-composed-verification.json`. The report binds the DOL, both C++ sources, linker script, verifier, harness, and compiled ELF. The original parser-only 660-case report remains intact.

The composed suite is now ingested by the full-game inventory as stronger evidence for `func_800B1C78`. Inventory refresh and 13-input reconciliation passed. Current generated inventory: **1,485/2,385 routines**, **293,828/965,056 total code bytes**, **273,412/771,668 game-specific bytes (35.4313%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. This fresh refresh differs from checkpoint 269's totals; the generated live inventory is authoritative for the current workspace.

The original-source build was not rerun because no source was added to its module list or changed. The original-source bundle remains a successful 218-module relocatable build and is still nonmatching. No game boot/play validation was performed. Whole-game recovery remains incomplete.

## Changed paths

- `research/psr_renderer_cursor_parser_composed.ld`
- `tools/verify_psr_renderer_cursor_parser_composed.py`
- `tools/build_full_game_inventory.py`
- `build/research/psr-renderer-cursor-parser-composed-verification.json`
- `build/research/psr_cursor_composed_parser.o` and `psr_cursor_composed_decoder.o`
- `build/research/psr_renderer_cursor_parser_composed.elf`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`, `WORKSPACE_STATUS.txt`

## Next work

Compose `func_800B1BE0` into the already verified cursor advance path `func_800B1EC4`, then exercise the renderer chain through Kitchen and arena callers. Continue recovering `Process__10CKitchenSE` and broaden work across player/combat, battle, engine/bootstrap, frontend, audio, SDK/runtime, and data/linker layout. Keep readable-source verification separate from exact instruction and full-DOL matching.
