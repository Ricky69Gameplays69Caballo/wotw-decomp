# Whole-game checkpoint 271 — end-to-end renderer cursor chain

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Composed verification

Extended the composed renderer differential to start at cursor advance `func_800B1EC4` and run the candidate C/C++ implementations of `func_800B1EC4`, descriptor parser `func_800B1C78`, and payload decoder `func_800B1BE0` together. The reference runs the pristine DOL implementations of all three. Across **205 scenarios**, the complete memory/global state, helper effects, return value, and ABI-preserved state matched. Scenarios exercise parser command and flag dispatch, decoder payload allocation/copy, existing deferred-list nodes, allocation failure, cursor count/array gates, and the end-of-entry condition. DOL allocator `func_800B1AA8` runs on both sides. `memcpy`, diagnostics, and allocation error helper behavior are modeled identically and their internals remain outside the claim.

Result: **PASS**, `build/research/psr-renderer-cursor-chain-composed-verification.json`. The report binds the pristine DOL, all three candidate sources, linker script, verifier, harness, and ELF. The inventory now uses the composed run as the verification entry for `func_800B1EC4`; parser and decoder have their own reports and the prior parser-only report remains intact.

Inventory refresh and 13-input reconciliation passed. The first inventory refresh after adding the new suite correctly rejected a stale Kitchen render report because that report hashes `tools/build_full_game_inventory.py`; rerunning `tools/verify_kitchen_render.py` refreshed its evidence (1,536 cases), after which inventory returned to **1,486/2,385 routines**, **294,812/965,056 total code bytes**, **274,396/771,668 game-specific bytes (35.5588%)**, **544 assembly fallbacks / 465,308 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The source bundle remains a successful 218-module relocatable build, not a matching DOL. It was not rebuilt because this milestone added composed verification only. No game boot/play validation was performed.

## Changed paths

- `research/psr_renderer_cursor_chain_composed.ld`
- `tools/verify_psr_renderer_cursor_chain_composed.py`
- `tools/build_full_game_inventory.py`
- `build/research/psr-renderer-cursor-chain-composed-verification.json`
- `build/research/psr_cursor_chain_advance.o`, `psr_cursor_chain_parser.o`, `psr_cursor_chain_decoder.o`, and `psr_renderer_cursor_chain_composed.elf`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`, `WORKSPACE_STATUS.txt`

## Next work

Resume whole-game coverage beyond the renderer helpers. The Kitchen event's `Process__10CKitchenSE` remains assembly-backed, with only verified path segments; inspect the remaining control-flow and state branches and recover a readable full-entry candidate. Continue coverage across player/combat, battle, engine/bootstrap, frontend/audio, runtime, and binary/data layout. Keep source behavior verification distinct from exact instruction and full-DOL matching.
