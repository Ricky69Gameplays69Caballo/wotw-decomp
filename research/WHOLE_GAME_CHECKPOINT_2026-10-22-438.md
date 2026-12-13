# Whole-game checkpoint 438 — unverified candidates for remaining fallbacks

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Goal

`finish the remaining decompilation functions without verifying if their work, just leave them as unverified, do it fast over quality`

## What changed

- New file `research/unverified_candidates.cpp`, registered in `tools/build_full_game_inventory.py` as the `unverified_candidates` suite. Functions defined there are credited only as `RECONSTRUCTED_UNVERIFIED`.
- About 47 functions have unverified C++ candidates, including `func_8008BC40`, `func_800BAAA4`, `func_800CB8E4`, `func_800ACA90`, `func_800CDA54`, `func_8008C36C`, `func_800C8434`, `func_800BEE84`, `func_800BE310`, `func_800804A0`, `func_800C1480`, `func_800BE3B8`, `func_800AEB34`, `func_800AC4E8`, `func_800AC74C`, `func_800BE498`, `func_800AE6F4`, `func_800BF728`, `func_800B83E8`, `func_800B9D48`, `func_800BA478`, `func_800C03A8`, `func_800C0460`, `func_8008F2E8`, `func_800AECB0`, `func_800BC3F4`, `func_8008EEF8`, `func_80090314`, `func_800BF97C`, `func_800C9AE0`, `func_800BEF14`, `func_80080A24`, `func_800C10D0`, `func_80080548`, `func_80083524`, `func_800AC594`, `func_8009E1E0`, `func_800B8304`, `func_800816B4`, `func_800B25E4`, `func_800B7FD0`, `func_800C15E8`, `func_800C152C`, `func_8009D7A0`, `func_80080960`, `func_800B648C`, `func_8009ECC0`.
- Remaining game `func_` fallbacks after this pass: about 230 (SDK and runtime symbols are tracked separately).

## Known issues

- None of these candidates was compiled or run against the DOL. Several are approximations. Examples: `func_8008BC40` (never-returning hardware write), `func_800AC4E8`/`func_800AC74C`/`func_800AC594` (debug EXI routines), `func_800816B4` (`f2` treated as 1.0), `func_80083524` (uses the C library formatter), `func_800AE6F4` and `func_800C9AE0` (partial spans).
- `func_8007EDB8` (result in `r12`), `func_800C9198` (depends on the caller's return address), and `func_800B6178` (varargs prologue) are not yet candidates.
- `GXEurgb60Hz480IntDf` is declared extern in `func_800B648C`; its address is not resolved here.

## Build status

- Inventory rebuilt: 1,632 verified (38.77%), 340 assembly fallbacks, 60 RECONSTRUCTED_UNVERIFIED. Of the fallbacks, 212 are game `func_` routines; the rest are SDK or runtime names.
- Later additions in this pass also include `func_800BBD28`, `func_800BC160`, `func_800C99F8`, `func_800815C8` (approximate sine series), `func_800C15E8`, `func_800C152C`, `func_8009D7A0`, `func_80080960`, `func_800B648C`, `func_8009ECC0`, `func_800BBF20`, and `func_800CB478`.
- Verified count is unchanged. The Kitchen report hashes `tools/build_full_game_inventory.py`, so any edit to that file must be followed by `tools/verify_kitchen_render.py`, or the Kitchen credit is dropped.
