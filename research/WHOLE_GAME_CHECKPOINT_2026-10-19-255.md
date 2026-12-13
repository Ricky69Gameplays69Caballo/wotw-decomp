# Whole-game checkpoint 255 — animation channel mapping

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovered routine

Reconstructed `func_800D0774` at `0x800D0774` (388 bytes) as readable C and integrated it into the original-source build. It maps two angular channel values through float32 scaling and the original unsigned-conversion helper, uses the channel mapping table at `0x8018FA10` to fill five channel fields, branches on mode 3 for one field, clears the channel's active marker, and updates two scaled outputs. The `func_800CDC64` mode getter, conversion helper, DOL table, and SDA constants remain original dependencies.

## Verification

`tools/verify_func_800D0774.py` compiled a standalone PPC candidate and compared it against the pristine DOL in **480 cases**. Inputs include active/inactive early return, mode 3 and alternate modes, values around zero and ±2π, and 384 deterministic randomized records. The suite compares the complete 0x2C-byte channel record, affected mode/scale SDA globals, stack, SDA registers, LR, saved GPR/FPR state, and preserved CR. Original table and helper execution are shared in both runs. Result: **PASS**, `build/research/func-800D0774-verification.json`.

Evidence hashes (SHA-256):

- Candidate source: `D95415CFE3C67234908E56C93F8F1F606E9F6B3CBB901304C2D6E2CB80273D1A`
- Linker script: `3E70C6DC54DCA1E4D430D8D50BE0D6DB4A0C575F8AE661B409E2B72B047F2867`
- Verifier: `9505AE7DB646AC1E1A23CF20F8C904B7B68097D996493C359B23AD02D459FA83`
- Verification report: `7E77AB8259CA2C99E37F3FC86B73D97C1AD2A4C7A20D8D3932ADFFD504B55124`
- Compiled candidate ELF: `F7D01C8E372B76248DF12C654EC0C1BCE53E39F1CBA8B44D4C7A80933EE3D5E4`
- Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Build and inventory

The original-source relocatable build succeeded with 205 source modules. The full inventory and 13-input reconciliation succeeded. Current inventory: 1,476/2,385 verified routines; 290,860 verified bytes total, including 20,416 SDK/runtime bytes; 270,444/771,668 game-specific bytes (**35.0467%**); 554 assembly fallbacks totaling 469,260 bytes; 355 SDK/runtime routines totaling 172,972 bytes. The output is still a relocatable object and does **not** match the original DOL. No boot or gameplay validation was performed.

Build object SHA-256: `3F7054C25437545E25B3BFE0A1EBC5D4A1381ADED343789ACC9AF0F772452D04`.  
Build manifest SHA-256: `ABB18DC94B0117B7BE146B76582F5179C43D8837B1E3AD8FCF13A21FC798194D`.  
Progress JSON SHA-256: `90D655BCEEF83CE09B635A1FC4A24A5D2DA39A00B67616318C33EFF386A09E0F`.

## Changed paths this checkpoint

- `research/func_800D0774_candidates.cpp`
- `research/func_800D0774.ld`
- `tools/verify_func_800D0774.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/func-800D0774-verification.json`
- `research/FULL_GAME_PROGRESS.json`
- `research/FULL_GAME_PROGRESS.md`
- `research/MERGED_DECOMP_PROGRESS.json`
- `research/MERGED_DECOMP_PROGRESS.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-255.md`

The workspace is not a Git checkout, so this is a relative changed-path list, not a Git diff against `BASELINE_MANIFEST.json`.

## Continuation

Trace the two callers (`0x800D0008`, `0x800D044C`) and their related constructors; recover additional channel initialization/mapping and resource dispatch paths, while continuing across unrelated gameplay, frontend, audio, engine, SDK/runtime, and original layout/linking work. The whole-game objective remains unfinished.
