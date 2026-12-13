# Whole-game checkpoint 257 — animation context worker

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovered routine

Reconstructed `func_800CFDF8` at `0x800CFDF8` (720 bytes) as readable C and integrated it into the original-source build. It initializes a renderer context, walks the linked animation-channel list, dispatches all 18 channel kinds, accumulates the resulting scalar/color/material values, emits the combined update, and links the context into the shared queue with interrupt protection. Its channel conversion/mapping and OS interrupt helpers remain original dependencies.

## Verification

`tools/verify_func_800CFDF8.py` compiled a standalone PPC candidate and compared it with the pristine DOL in **75 cases**: all 18 channel kinds in modes 0 and 3, each with an empty or populated queue head, plus mixed and unknown-kind lists. It compared complete context/object/node memory, the previous queue node, SDA and channel-output globals, renderer/event service arguments (GPR and FPR1), stack/SDA/LR, saved GPR/FPR state, and preserved CR. The renderer initialization/update and event-service boundary (`0x800CCBD0`, `0x800CCA64`, `0x800CCEEC`, `0x800CCC34`, `0x800CDC6C`) was intercepted identically in both runs; channel mapping/conversion and interrupt routines executed from the original DOL. Result: **PASS**, `build/research/func-800CFDF8-verification.json`.

Evidence hashes (SHA-256):

- Candidate source: `155CADDCF1978F88DA50AC0EBF8B1DE2D5D484BCE04DE4B2CC05E52E7ADBD86F`
- Linker script: `281A0EFE6A245F57086F956720D0B1FA25C086F9842C4FAF24054725C740D40F`
- Verifier: `603749A9F89FDCBB963E8CDFB3289EE9BADA6E301846DF2BC0BA26507BD07DCE`
- Verification report: `377458E6D3677F462DF08CDB0482F4F431A49DE33BF99408BB5180D65CC2D57A`
- Compiled candidate ELF: `FC8AB38E099540FE444859D211894E6AEEE5FF1EB995D4A3DE2FB54111F7227A`
- Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Build and inventory

The original-source relocatable build succeeded with 207 modules. Full inventory and 13-input reconciliation succeeded. Current inventory: 1,478/2,385 verified routines; 292,324 verified bytes total, including 20,416 SDK/runtime bytes; 271,908/771,668 game-specific bytes (**35.2364%**); 552 assembly fallbacks totaling 467,796 bytes; 355 SDK/runtime routines totaling 172,972 bytes. The output remains nonmatching. No boot or gameplay validation was performed.

Build object SHA-256: `6B04E73AA69A080C396A6FB2368C2BA5A7FDFA39DB3FDEFB1F67E31DA2E9BEC2`.  
Build manifest SHA-256: `CD9B05297797E3035A2AA235337EAFD682B3CE0FB2D9FEEFA5F39CD3646A7DF9`.  
Progress JSON SHA-256: `537E2366E1ADF72952896742684E23BC76EAB4CCAE435A439B94B0031D32AD96`.

## Changed paths this checkpoint

- `research/func_800CFDF8_candidates.cpp`
- `research/func_800CFDF8.ld`
- `tools/verify_func_800CFDF8.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/func-800CFDF8-verification.json`
- `research/FULL_GAME_PROGRESS.json`
- `research/FULL_GAME_PROGRESS.md`
- `research/MERGED_DECOMP_PROGRESS.json`
- `research/MERGED_DECOMP_PROGRESS.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-257.md`

The workspace is not a Git checkout, so this is a relative changed-path list rather than a Git diff against `BASELINE_MANIFEST.json`.

## Continuation

Continue recovering complete animation/resource processing paths, validate the renderer/event service behaviors currently intercepted, and then move across additional gameplay, engine, audio, and frontend subsystems. Whole-game readable recovery and original matching-DOL/data-layout work remain incomplete.
