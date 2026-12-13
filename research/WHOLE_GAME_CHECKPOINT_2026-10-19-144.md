# Whole-game decompilation checkpoint — RNG twist and stream consumer

## Recovery increment

Reconstructed `func_800BFD44` (372 bytes) and `func_800BFEB8` (124 bytes) in `research/frontend_misc_candidates.cpp`, completing the frontend RNG seed/refill/consume chain alongside `func_800BFD04`.

`func_800BFD44` seeds with the original default `0x1105` only when its signed index is below -1, twists the 624-word state with the in-place MT recurrence, resets the index to 623, advances the cursor to word 1, and returns the tempered word 0. `func_800BFEB8` decrements the index, tempers the next cursor word when still nonnegative, and calls the refill routine once the index becomes negative.

The combined frontend verifier passes 428 pristine-DOL cases: 64 twist/refill states including sentinel index values and 128 consumer states spanning ordinary draws and exhaustion. It compares the full 624-word state, cursor/index globals and neighboring guard words, returned values, stack, and ABI-preserved registers/FPRs. The earlier frontend init/reset/pending-reset checks remain in the same 428-case report, and the shared-source cleanup proof was rerun (8 cases).

## Build and inventory

Original-source relocatable build succeeds with 120 modules/121 artifacts. `original_recovered_all.o` SHA-256: `1df70c8dc5440e41ee287053dd87deb82d521021ee5f4220cd6cdf1f84666d73`; it is not a matching DOL. Inventory and 13-input reconciliation pass. Coverage is 1,370/2,381 routines and 271,132/771,668 game-specific bytes (32.4901%); 656 assembly fallbacks/488,988 bytes and 355 SDK/runtime routines/172,972 bytes. No boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `cfed9d23cd63d095464f5b95d89e59e307287f9b4cb359dc07ea078109509721`
- `tools/verify_frontend_misc_init.py` — SHA-256 `8619bed4e690b76a7662d4859518e9c30be297cd49c23effd8728d78975f7459`
- `tools/build_full_game_inventory.py` — SHA-256 `3ef11e36c449d322c81985de164e82847ef92279ffb35b6e084573e1a34edbd6`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `e4f2160611bcc2423118f946a7690b1a549ff57fc2567fa00367f2c4e20e626a`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `3e69cb5b507eed2af21879cf568636f008e1ce509f1cbc19461d268dd3cf0054`
- Refreshed original build, inventory, merged reconciliation, `WORKSPACE_STATUS.txt`, and `NEXT_STEPS.txt`

## Next

1. Recover the remaining RNG setup/consumer wrappers around `0x800BFD04–0x800BFF70`, then trace callers that use the stream.
2. Continue nearby frontend routines and the `func_80031FBC` environment/collision branches.
3. Continue the remaining game-owned fallbacks across collision, player/combat, arena logic, frontend, and audio/runtime; pursue executable matching separately.

The whole-game decompilation remains active and incomplete.
