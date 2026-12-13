# Whole-game checkpoint 229 — event channel scaling

Recovered and integrated the 124-byte entrypoint `func_800BEAA8`, which applies overall, per-channel, and secondary event scale factors before calling the renderer. Differential verification passed 55 pristine-DOL cases with 0–16 channels and randomized finite float factors; ordered renderer arguments, object memory, ABI state, and return were compared. The following local entry at `0x800BEB24` is separately represented as assembly fallback. The inventory boundary was split so only the verified 124-byte routine receives completion credit.

The original-source build passed with this candidate included; inventory refresh and 13-input reconciliation passed.

## Inventory

- Catalogued routines: 2,385 (includes the newly split local assembly entry)
- Complete verified routines: 1,443 (282,960 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 262,544 / 771,668 bytes (34.0229%)
- Assembly fallback: 587 routines / 477,160 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_animation_scale_candidates.cpp`: `86e7dbeb7d12e93f295457b75c928460924120e391bb9999af15a5273d2a0ff6`
- `research/event_bank_animation_scale_candidates.ld`: `1817aa5693614987a208becdad814656d9eb9411455598f8ac4aa0c3e9f1f6b5`
- `tools/verify_event_bank_animation_scale.py`: `53463cf0fd8a39b7ee13a70c7ca9e188e6892e6cbd98ad732343777506273d9c`
- `tools/build_full_game_inventory.py`: `6d5b469ce4c0015a60bc662c1a95a01c079fd6b15429762dce754a75b373d579`
- `tools/build_original.py`: `4fdc27daae37b8f9e7a967189494cbc03629f12d061723cb0047f601bd0f463b`
- `build/research/event-bank-animation-scale-verification.json`: `7235c51ce6891ffbd253dc236147b95fa202a17d757e265419294e57865f2b3d`
- `research/FULL_GAME_PROGRESS.json`: `edec9943c200a9a019b327db35d48e17707aaad411d2b05af7b77eed2c1e6b72`
- `research/MERGED_DECOMP_PROGRESS.json`: `e0a877c0f6a44867f7667e6e0bd04064ceb23117f86dd4df799565d6063979f9`

## Next work

Continue `func_800BD8D0` (2,464 bytes), then recover the adjacent local entry at `0x800BEB24` and other renderer/resource dependencies. Whole-game decompilation remains unfinished.
