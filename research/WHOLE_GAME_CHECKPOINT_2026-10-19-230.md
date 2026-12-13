# Whole-game checkpoint 230 — event channel descriptor update

Recovered and integrated the 320-byte local entry `func_800BEB24`, which finds a channel, applies descriptor ranges, updates per-channel values, and invokes renderer setters. Differential verification passed 65 pristine-DOL cases across channel hit/miss positions, sentinel/default descriptors, and varied ranges. The range-conversion and renderer boundaries were intercepted identically; ordered calls, object/descriptor memory, ABI registers, stack, and return were compared.

The original-source build passed with the candidate. Inventory sizing now splits `func_800BEAA8` (124 bytes) and `func_800BEB24` (320 bytes) at their actual entry boundary; both routines are independently verified. Inventory refresh and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2,385 (including the identified local entry)
- Complete verified routines: 1,444 (283,280 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 262,864 / 771,668 bytes (34.0644%)
- Assembly fallback: 586 routines / 476,840 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_channel_update_candidates.cpp`: `1f5f92f66f2e08fca13de199a33533eb8a85c644fb720991078d3fcf172d1a6a`
- `research/event_bank_channel_update_candidates.ld`: `c06f07432f21335a57936a5b489e21ce0919f8a1bdcc9e06c4c6b48fe3f48841`
- `tools/verify_event_bank_channel_update.py`: `424c63e3eb437fc9bb01fea618f3c712f0af7f88c376775d062b03d25500a245`
- `tools/build_original.py`: `576b803b95416144bd336f000e6345c8208d5c5e47697139e63ad8513e9db124`
- `tools/build_full_game_inventory.py`: `17447fc2156cf2049855a4852e20e0cdcc86fdcedd896200e87a4134a6446f31`
- `build/research/event-bank-channel-update-verification.json`: `8a091776c189fb5a47806aa2210b5d2848824cee8a6faae045a1dbeff0de86f3`
- `research/FULL_GAME_PROGRESS.json`: `942b92bbe5d749a787ec2be75584b8938de338fc15b6fa0a27359f316f0b0eff`
- `research/MERGED_DECOMP_PROGRESS.json`: `558766644c63a7174cb79be24ec2d87ae2e2897bc1a5164d50331e99f44a6835`

## Next work

Recover `func_800BEC64` (248 bytes), the float-range selector used by the new channel-update entry and the event initializer. Then continue `func_800BD8D0` (2,464 bytes) and its resource/renderer paths. Whole-game decompilation remains unfinished.
