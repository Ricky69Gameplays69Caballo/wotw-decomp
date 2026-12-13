# Whole-game checkpoint 231 — float-range conversion

Recovered and integrated `func_800BEC64` (248 bytes), which converts float bounds to the engine's scaled unsigned range, selects an integer using the RNG, then converts the result back to a normalized float. Differential verification passed 81 cases covering equal and reversed bounds, negative/positive intervals, signed conversion boundary crossings, and randomized bounds/RNG values. The RNG boundary was intercepted identically and returned float bits, saved registers, and stack were compared.

Revalidated `func_800BEB24` (320 bytes) in 65 cases with the recovered float-range helper composed into the candidate. The original-source build passed; inventory refresh and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2,385
- Complete verified routines: 1,445 (283,528 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 263,112 / 771,668 bytes (34.0965%)
- Assembly fallback: 585 routines / 476,592 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_float_range_candidates.cpp`: `7ba1dfbe1d7279bedda8e09e8efaba7da7b770e780821a4cd3ff3ff58938bb4a`
- `research/event_float_range_candidates.ld`: `34619b6bf7c5e6ce7cea825e4652cd15baea1a8e346f391573be27c160050659`
- `tools/verify_event_float_range.py`: `a219c55496eaffda20840ea30012899ffa1714881310155f98d4c8d4fea35621`
- `tools/verify_event_bank_channel_update.py`: `0a7f190ac0a66fdb911d9d9e461dd75b63a649099df5605c4b074efe1ad80b37`
- `tools/build_full_game_inventory.py`: `4a25bfb2f493301a8ed6de1ab766d7ffe82da1182e0a4cbb4f566e51d2e8e5de`
- `build/research/event-float-range-verification.json`: `a62934cc19dfad8125c28265f0c843cf3a52f481893ef32cb6b72bc631ac6c34`
- `build/research/event-bank-channel-update-verification.json`: `61454c91c62505c6f8df8aa62c889b0df658886240ab4ce32cca3a20644eaea1`
- `research/FULL_GAME_PROGRESS.json`: `05046eb37f94e351b7d9c646ce2de529a8b8f633b99ea4be544b3b548880abc3`
- `research/MERGED_DECOMP_PROGRESS.json`: `6201c89ad362ee7cdb10437b0c84ff6c69ab8d9abe52e08c9a810da29ca5335a`

## Next work

Continue `func_800BD8D0` (2,464 bytes), now with its channel update and float-range helpers recovered. Several renderer/resource calls remain assembly-backed. Whole-game decompilation remains unfinished.
