# Whole-game decompilation checkpoint — frontend core initialization dispatcher

## Recovery increment

Reconstructed complete 196-byte `func_800C023C` in `research/frontend_misc_candidates.cpp`. It logs each attempt and rejects re-entry when the active word at `0x80259730` is nonzero. On success it initializes the resource using `(resourceKey, savedArgument)`, stores the resource and saved argument, runs the service initialization sequence, stores the active mode, conditionally calls frontend object setup when the mode is nonzero, runs two final mode services, stores the caller's final value, sets the active word to one, and returns one. The busy path logs the second message and returns zero without changing state or calling initialization services.

The combined frontend verifier passes 1,282 cases across sixteen routines. For this dispatcher, 64 cases cover the busy and success branches, zero/nonzero mode, randomized five-argument tuples, ordered dependency calls, selected service arguments, global writes, and return values against pristine DOL execution. External service internals are intercepted at their entries. Shared cleanup verification passes 8 cases.

Original-source relocatable build, inventory and 13-input reconciliation pass. Inventory reports 1,380/2,381 routines and 272,232/771,668 game-specific bytes (32.6327%); 646 assembly fallbacks/487,888 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `c66117a8587e28b01ff2be724f121661632e12a51a8a6ed4ee395e732c142ac5`
- `tools/verify_frontend_misc_init.py` — SHA-256 `0e4d5e7f5cd96d32c1c314ca575bc667d972519634773b598c27b6df0dd7d247`
- `tools/build_full_game_inventory.py` — SHA-256 `71f25e9d93346958a4a9705835d9ea2c2b1b15afa3d4ddb9b5f10deb7c8e2b15`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `9458d3d0edef18620bf0f609a95216bbbb933475b47f02bf6cc25cadac42b7aa`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `2c26b80841ac5862bdf6f6b06ca6882a99ca59893aad1db5525c8eaa46e8a0ad`
- `build/original-build/original_recovered_all.o` — SHA-256 `0966b76acb9efc1f6d317f82c63bac23a4209aca62f9419a948cd6863baec1d8`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `095ead4bfb2adaecee346753563886e20820c4b09ba2c79203ce27552a0dc8ee`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `9c9f6a2bcd7f28bb4c4c7057d856c96e991a29e706b8f265f272e28f3dacfd20`

## Next

1. Continue adjacent frontend lifecycle and resource paths, following DOL function boundaries and retaining explicit helper boundaries.
2. Continue `func_80031FBC` environment/collision paths and recover additional complete game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
