# Whole-game checkpoint 258 — renderer-context queue removal

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovered routine

Reconstructed `func_800D00C8` at `0x800D00C8` (124 bytes) as readable C and integrated it into the original-source build. It removes a renderer context from the global doubly linked update queue, repairs the head and neighboring links while interrupts are disabled, restores interrupts, and releases the context's renderer resource. The OS interrupt routines remain original dependencies; the renderer resource-release helper is an intercepted dependency in this focused test.

## Verification

`tools/verify_func_800D00C8.py` compiled a standalone PPC candidate and compared it against the pristine DOL in **36 cases**, covering removal of every node position in queue lengths 1 through 8. The verifier compared all queue node bytes, shared head pointer, resource memory, cleanup pointer, stack/SDA/LR, saved GPR/FPR state, and preserved CR. `func_800CEAE8` is intercepted identically and its pointer argument compared; OS interrupt routines execute from the original DOL. Result: **PASS**, `build/research/func-800D00C8-verification.json`.

Evidence hashes (SHA-256):

- Candidate source: `8F41258817168E0073868BCFEB54683272D9D931D966E39E0C2180D4CF3BDF48`
- Linker script: `EF7EC4FC3AFDFA1B9F2D7541AA686C1758539DA2254FC5303A3141F9A9D5A798`
- Verifier: `42677F851BBBA5338A76728F3C03B08D43BDA2C2946D9EBC0FB4D754DC9CEB7E`
- Verification report: `A938B561C83344AF010E28A1ED2CDA45955DB10B9200770A115EB32C3EACA6E6`
- Compiled candidate ELF: `2BEF1A842DE5F00D2DE80A159172589AF10FB3F65161EEA4656009F465B37D02`
- Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Build and inventory

The original-source relocatable build succeeded with 208 modules. Full inventory and 13-input reconciliation succeeded. Current inventory: 1,479/2,385 verified routines; 292,448 verified bytes total, including 20,416 SDK/runtime bytes; 272,032/771,668 game-specific bytes (**35.2525%**); 551 assembly fallbacks totaling 467,672 bytes; 355 SDK/runtime routines totaling 172,972 bytes. The object does not match the original DOL. No boot or gameplay validation was performed.

Build object SHA-256: `F6AE94AA482356F43361F20432F2DA39728CB43D31CA2C2229C213F3BFB2F3A9`.  
Build manifest SHA-256: `3F5A756FF3F55FCF432EDC19D611EDFCBE2CB7DC5DFA01EFD96848EBD4820BD1`.  
Progress JSON SHA-256: `9D18F756B17AC8BBC968F10286983E2E39DB16E61D56963DCC3574C7EEA27D71`.

## Changed paths this checkpoint

- `research/func_800D00C8_candidates.cpp`
- `research/func_800D00C8.ld`
- `tools/verify_func_800D00C8.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/func-800D00C8-verification.json`
- `research/FULL_GAME_PROGRESS.json`
- `research/FULL_GAME_PROGRESS.md`
- `research/MERGED_DECOMP_PROGRESS.json`
- `research/MERGED_DECOMP_PROGRESS.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-258.md`

The workspace is not a Git checkout, so this is a relative changed-path list rather than a Git diff against `BASELINE_MANIFEST.json`.

## Continuation

Continue recovering queue processing and validate the renderer resource-release dependency; then proceed across additional engine, player/combat, world, frontend, audio, and original build/data-layout systems. The whole-game objective remains unfinished.
