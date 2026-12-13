# Whole-game checkpoint 256 — animation channel dispatcher

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovered routine

Reconstructed `func_800D0204` at `0x800D0204` (744 bytes) as readable C and integrated it into the original-source build. The dispatcher walks linked animation-channel records and handles all 18 recognized channel kinds, including table-based mapping, integer and float accumulators, channel steppers, and interpolated channels. It then applies the collected values through the renderer setters. The final renderer setters and channel helpers remain original DOL dependencies; the candidate reconstructs the dispatcher itself.

The DOL's `func_800CDC6C`/context queueing sequence belongs to a neighboring function and is not inside the `func_800D0204` boundary. The candidate and verifier follow the actual 744-byte span ending at `0x800D04E8`.

## Verification

`tools/verify_func_800D0204.py` compiled a standalone PPC candidate and compared it against the pristine DOL in **39 cases**: every channel type 0–17 in modes 0 and 3, two mixed linked lists, and an unknown-type list. The harness compared the entire 0x40-byte context, 0x300-byte object, channel-node records, affected SDA/output globals, renderer setter arguments (including FPR1), stack/SDA/LR, saved GPR/FPR state, and preserved CR. The animation channel, conversion, and final output setters execute from the pristine DOL in both runs. The renderer setter entry points `0x800CCA64`, `0x800CCEEC`, and `0x800CCC34` are intercepted identically and their arguments compared. Result: **PASS**, `build/research/func-800D0204-verification.json`.

Evidence hashes (SHA-256):

- Candidate source: `7554D27E29B47D923F31FEE4165B21F15BE0D05237FC8E155611EDDCF6683B92`
- Linker script: `2D5A24E5401C38ADFF988E8129B5F4146EBDADE340822B79DCA540A2E2BBE5B2`
- Verifier: `92BB69F44B808537385F6BAD21727C6C6DB4996C2A13EA486D891222BD0F01F9`
- Verification report: `7B0EB795DE578F884CB5604D659AB54F8F3F7D6E5E450E32FF7D46971501182C`
- Compiled candidate ELF: `84DFB45DB557E9A941B4F0128F882BF14375434987FE07C85D7D905062743232`
- Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Build and inventory

The original-source relocatable build succeeded with 206 modules. Full inventory and 13-input reconciliation succeeded. Current inventory: 1,477/2,385 verified routines; 291,604 verified bytes total, including 20,416 SDK/runtime bytes; 271,188/771,668 game-specific bytes (**35.1431%**); 553 assembly fallbacks totaling 468,516 bytes; 355 SDK/runtime routines totaling 172,972 bytes. The object does not match the original DOL. No boot or gameplay validation was performed.

Build object SHA-256: `189429D9FFD1FD9DECB24A35A06E16328B459D158C68C0C8C8BCB578724BA585`.  
Build manifest SHA-256: `4E94A5AE6872733FDF3AD79C646F85A17ADD28C64CB6637CB96400E6070D0E08`.  
Progress JSON SHA-256: `B7915719283018ABC4CA81DB9430FCACAE30DA0A0681B4301F802F6FD08C62E4`.

## Changed paths this checkpoint

- `research/func_800D0204_candidates.cpp`
- `research/func_800D0204.ld`
- `tools/verify_func_800D0204.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/func-800D0204-verification.json`
- `research/FULL_GAME_PROGRESS.json`
- `research/FULL_GAME_PROGRESS.md`
- `research/MERGED_DECOMP_PROGRESS.json`
- `research/MERGED_DECOMP_PROGRESS.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-256.md`

The workspace is not a Git checkout, so this records relative changed paths rather than a Git diff against `BASELINE_MANIFEST.json`.

## Continuation

Continue following the engine's animation and renderer data paths, then move to other major game systems. The whole-game readable recovery and original DOL/data-layout/matching work remain unfinished.
