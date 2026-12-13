# Whole-game checkpoint 233 — renderer channel and vector setters

Recovered and integrated `func_800C5634` (220 bytes), which applies channel values to primary and optional secondary renderer color slots. Differential verification passed 78 cases across enable/lookup/active gates, secondary sentinels, and value conversion; the verified `func_800C5A78` helper ran directly from DOL.

Recovered and integrated `func_800C5710` (172 bytes), which stores normalized two-axis values in the renderer registry. Differential verification passed 77 cases across global/lookup/record gates and varied divisors.

The original-source build passed with both additions. Inventory refresh and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2,385
- Complete verified routines: 1,449 (284,308 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 263,892 / 771,668 bytes (34.1976%)
- Assembly fallback: 581 routines / 475,812 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_renderer_channel_candidates.cpp`: `32d8470fa40438e74de31c21196b8a655bc9b1e2cee3c3569881b382dfd8b5ff`
- `research/event_renderer_channel_candidates.ld`: `59ee9fc7b50d62a331425564999db8c185da005e9b4f90d710d77555e706a2c5`
- `tools/verify_event_renderer_channel.py`: `7c7fc01d94bc249487965e54024d0a52e64067e70d776e4f8410872cb1b824e0`
- `research/event_renderer_vector_candidates.cpp`: `dc1cdef51b73cac16e96d3bf36747818c4bfa7479b6aae9bd951fe2babd2a277`
- `research/event_renderer_vector_candidates.ld`: `3b69d4b58b437b980d17350955d7749e2683571ac2d62fd93c77f4e93e2a3807`
- `tools/verify_event_renderer_vector.py`: `d31cc5b1a6900e82541dd58b4efab61270686cad3b4fbd081579f56bee49e802`
- `tools/build_original.py`: `91c238c73f5aa8c8b0fbc03b1cca722ce6eaa53bf9520e21122bd0cd81462348`
- `tools/build_full_game_inventory.py`: `f293dcb5ec22e19bad7c1da51de7f8a76ec662b1156916937258d15c6cb0991b`
- `build/research/event-renderer-channel-verification.json`: `64975be45138e42426e3a14be39ad6f23407fce7bdf069df53f6661fa02589cf`
- `build/research/event-renderer-vector-verification.json`: `382040bead51141ad486c46c7634248724b66106a47ea1614efd1ae275431461`
- `research/FULL_GAME_PROGRESS.json`: `3b7d019fc51aab04b365a330e83859a3464fa9732d8b871b8e9d55be667e1944`
- `research/MERGED_DECOMP_PROGRESS.json`: `ce1dbd375fe3c56e5213c39f20414d5b78daac9efafecd33e7a34801424190cf`

## Next work

Continue `func_800BD8D0` (2,464 bytes) by recovering its remaining resource/renderer paths, including `func_800C316C` and `func_800C57C0`, then expand initializer differential coverage. Whole-game decompilation remains unfinished.
