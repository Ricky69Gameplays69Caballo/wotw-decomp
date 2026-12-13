# Whole-game checkpoint 247 — packed image-state loader

The user's active objective remains decompiling the entire original Tom and Jerry: War of the Whiskers GameCube game. The attached goal text is scope and workflow guidance; it does not replace or narrow the user's request.

Recovered `func_800C45F0` (416 bytes) as readable C. It resolves the renderer handle, reads the packed image descriptor, applies the horizontal offset to the relevant fields, and calls the renderer state helpers. The first differential run found a single halfword mismatch: the candidate passed `1` to `func_800CCB84`, while the original leaves `r4 = 0`. After correcting the argument, all 299 pristine-DOL cases passed across all 64 handle indices, formats 0/10/25/0xFFFF, unsigned offset boundaries, randomized offsets, and null/missing-resource exits. Comparisons cover return/call sequence, renderer records and object bytes, source image, saved registers/FPRs, stack and CR. The helper dependencies execute as compiled C in the candidate path; logger and OS interrupt boundaries are intercepted identically.

Integrated the candidate into the original-source relocatable build and the full-game inventory. A one-source increase made Windows reject the expanded linker argument list with `[WinError 206] The filename or extension is too long`; `tools/build_original.py` now supplies object paths via a response file, after which the build succeeded. Inventory refresh and 13-input progress reconciliation passed. Current inventory: 1,469/2,385 routines verified; 289,628 total verified bytes including SDK/runtime; 269,212/771,668 game-specific code bytes (34.8870%); 561 assembly fallbacks (470,492 bytes); 355 SDK/runtime functions (172,972 bytes). Original build remains relocatable/nonmatching. No boot/play validation was performed. Whole-game decompilation remains incomplete.

## Evidence hashes

- `research/func_800C45F0_candidates.cpp`: `f06dafed3e2e8505cb4c59cb129670f8236784a00b79a564abc1f58afb25a8a8`
- `research/func_800C45F0_candidates.ld`: `04b403c31839b73d6001faff9a0b66fa78f6edd3a89d1b43fcc3b0fdd80ba295`
- `tools/verify_func_800C45F0.py`: `ac3434e295f2fa67cb53214d9bd867d3a7c5f67d00a5bcdc9eb3cdd1d95a876d`
- `build/research/func-800C45F0-verification.json`: `226d3d3e6a22d0128a61dfab703a3b1196ae645d4a6794541d2ac89e15f98e57`
- `build/research/func_800C45F0_candidates.elf`: `1ea0ca4c4b28066e2b29d26b2552a6a7bc4c5fbd9341766c49907bb27b6e8e51`
- `tools/build_original.py`: `f81c9e76ec08e3f954d273c985b69ab60461fd41b5dbf622f3f99badd2877249`
- `tools/build_full_game_inventory.py`: `ea32a53e2fe27834dffd87b1b2f1b94a7c4d525764b877f5f82fb40bc87516a4`
- `build/original-build/original_recovered_all.o`: `27e276b2bf91511b967c41a68dd127290a54265167a756292513370806528d08`
- `build/original-build/original_build_manifest.json`: `164c99b4ccece7730bdc7f8b0ae386c04e7f587effe09bda778e4daad63ef4cf`
- `research/FULL_GAME_PROGRESS.json`: `2c18a3b26a00572c127b9f59e90289ee514068a995499b487d473090235f7b5d`
- `research/MERGED_DECOMP_PROGRESS.json`: `fe33f4ccb645daf76b97b9ba683ca98962d31955e2b48018f9db55f9096aa7bb`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: GTJE5L rev 0 SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Next work

Continue the 3,448-byte resource-format dispatcher `func_800C316C` using the assembly-derived map at `research/func_800C316C_resource_dispatch_map.md`, then trace its `func_800BD8D0` caller. Keep recovering and verifying branches in readable C while advancing other game subsystems and original DOL/data-layout recovery. The dispatcher is still assembly-backed; this checkpoint does not claim its recovery or the whole-game goal is complete.
