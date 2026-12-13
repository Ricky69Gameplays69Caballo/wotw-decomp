# Whole-game checkpoint 254 — animation channel completion

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovered routine

Reconstructed `func_800D08F8` at `0x800D08F8` (136 bytes) as readable C and added it to the original-source relocatable build. The routine exits when its channel is inactive. For an active channel it either clears the channel's configured flag and updates completion state, or marks the alternate state bit; it then loads the channel's pair of range values from the 24-entry `u16` table at `0x80190288` and clears the active field. The table bytes remain original DOL data and are read from the DOL in both test executions.

## Verification

`tools/verify_func_800D08F8.py` compiled a standalone PPC candidate and compared it with the pristine DOL in 1,088 deterministic cases. The suite covered active/inactive states, configured/unconfigured branches, all 24 valid table indices, and 512 randomized flag/channel combinations. It compared the full 0x20-byte channel, full 0x220-byte state record, stack, SDA registers, LR, saved GPR/FPR state, and preserved CR. Result: **PASS**, `build/research/func-800D08F8-verification.json`.

Evidence hashes (SHA-256):

- Candidate source: `61951FE82571ED183459F56E577BE2EC77F9195E0A5CA4A536BB0DDF5E3DBABB`
- Linker script: `98708AC4917BE320A341552C5C6B827192012438A68432A63DD3766CE4E239B2`
- Verifier: `E5D01134428124F9EC9073704F0AE853E04D75C6550E19A6B67489A19F6D005F`
- Verification report: `CC04E598C0E05F389BDD22716A22D4A8D36F6AD8AA0D7734E775B26B697852E3`
- Compiled candidate ELF: `BAE616EB0DBC194E799E69EEE55644726F95CD1ADD02E12169270C76366BD4EB`
- Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Build and inventory

The original-source relocatable build succeeded (`204` source modules). The inventory and 13-input reconciliation succeeded. Current inventory: 1,475/2,385 verified routines; 290,472 verified bytes total, including 20,416 SDK/runtime bytes; 270,056/771,668 game-specific bytes (**34.9964%**); 555 assembly fallbacks totaling 469,648 bytes; 355 SDK/runtime routines totaling 172,972 bytes. The build is still relocatable and **does not match the original DOL**. No boot or gameplay validation was performed.

Build object SHA-256: `072279BAE26B959C3B1E4C90BCCBFA7C5B85BC5F1817CE4CFDEE08A7732406B1`.  
Build manifest SHA-256: `ED61A47638CBCBB79FADC8300738D45BD99A695334CAF6F47B31B8A67FAC83ED`.  
Progress JSON SHA-256: `C387FBFC560369E83FE62F2669C2FED03F5A3E94BF801746CABB286231D0F3B4`.

## Changed paths this checkpoint

- `research/func_800D08F8_candidates.cpp`
- `research/func_800D08F8.ld`
- `tools/verify_func_800D08F8.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/func-800D08F8-verification.json`
- `research/FULL_GAME_PROGRESS.json`
- `research/FULL_GAME_PROGRESS.md`
- `research/MERGED_DECOMP_PROGRESS.json`
- `research/MERGED_DECOMP_PROGRESS.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-254.md`

This list records this checkpoint's edits; the workspace is not a Git checkout, so it is not a Git diff against `BASELINE_MANIFEST.json`.

## Continuation

Continue the original-game decompilation across all systems. Next, trace the two callers (`0x800D0008` and `0x800D044C`) and recover the larger adjacent channel-mapping routine `func_800D0774` or its constructor dependencies, then continue into unrelated whole-game backlogs. Keep the original build and data-layout/matching work active. The overall objective remains unfinished.
