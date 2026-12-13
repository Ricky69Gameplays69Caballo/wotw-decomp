# Whole-game checkpoint 259 — renderer context queue traversal

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovered routine

Reconstructed `func_800CFDB8` at `0x800CFDB8` (64 bytes) as readable C and integrated it into the original-source build. It reads the global renderer-context queue, dispatches each context through `func_800D0204`, and advances through the linked list. This complements the recovered worker (`func_800CFDF8`) and queue-removal path (`func_800D00C8`).

## Verification

`tools/verify_func_800CFDB8.py` compiled a standalone PPC candidate and compared it against the pristine DOL across **8 scenarios** with queue lengths 0, 1, 2, 3, 4, 8, 12, and 16. The verifier compared dispatch order, all queue bytes, the global head, stack/SDA/LR, saved GPR/FPR state, and preserved CR. `func_800D0204` is intercepted identically so this test isolates traversal; each context pointer is compared in order. Result: **PASS**, `build/research/func-800CFDB8-verification.json`.

Evidence hashes (SHA-256):

- Candidate source: `882DDB66965A1A99CA992D8FDC583B10775E2D4B9F14F293A6E700073F9A55E4`
- Linker script: `0F867B33C1A3CB1D4F124BE6571E16072579FB435591C881F3A706ED564DB29C`
- Verifier: `EA5F9F30409250583135F3BECF5B93A40A77C302A45BC0926D49FF9798E220B5`
- Verification report: `0DA127740D070974FB0DEEC1ABA8B9656AC95BA076EC39BD2CBBA313895D01D2`
- Compiled candidate ELF: `0B0B027E22D2D57C06A2AA628DDFB9286039228DECAC98551B613B8D1A3608AB`
- Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Build and inventory

The original-source relocatable build succeeded with 209 modules. Full inventory and 13-input reconciliation succeeded. Current inventory: 1,480/2,385 verified routines; 292,512 verified bytes total, including 20,416 SDK/runtime bytes; 272,096/771,668 game-specific bytes (**35.2608%**); 550 assembly fallbacks totaling 467,608 bytes; 355 SDK/runtime routines totaling 172,972 bytes. The output remains nonmatching. No boot or gameplay validation was performed.

Build object SHA-256: `3DFFC1BE1FBB4D7933A58E0EF623583B90C249F4386462466030FCE9C8829D2B`.  
Build manifest SHA-256: `A17DE942677C1D4342FF0370134F33A752C8FD4BA55E1222A0244BC40509FEFE`.  
Progress JSON SHA-256: `5985F3212AD3F53FFFD5C6A9AECA497540785DEDE3A19DDF65B1A7AB1CA669F0`.

## Changed paths this checkpoint

- `research/func_800CFDB8_candidates.cpp`
- `research/func_800CFDB8.ld`
- `tools/verify_func_800CFDB8.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/func-800CFDB8-verification.json`
- `research/FULL_GAME_PROGRESS.json`
- `research/FULL_GAME_PROGRESS.md`
- `research/MERGED_DECOMP_PROGRESS.json`
- `research/MERGED_DECOMP_PROGRESS.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-259.md`

The workspace is not a Git checkout, so this is a relative changed-path list rather than a Git diff against `BASELINE_MANIFEST.json`.

## Continuation

Validate the resource-release implementation used during queue removal, then continue beyond renderer/frontend paths into additional engine, gameplay, world, audio, and build/data-layout systems. The whole-game objective remains unfinished.
