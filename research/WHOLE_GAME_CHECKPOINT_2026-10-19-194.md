# Whole-Game Decompilation Checkpoint 194 — 2026-10-19

## Completed

Recovered and integrated `func_800CA040` (76 bytes), the front-end initialization dispatcher. It loads the OS version value from `0x80259888`, then calls `OSRegisterVersion`, `func_800CA14C`, `func_800CC860`, `func_800CBD84`, `func_800CA5B0`, `func_800CB138`, and finally `func_800CB544` with the original argument. Differential verification passed 256 calls, comparing the full seven-service order, version and final arguments, return register, stack/SDA and callee-saved GPRs. Every service body was intercepted identically to isolate this dispatcher. Original-source relocatable build, inventory and 13-input reconciliation passed. The full DOL remains unmatched.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1410
- Verified code: 276024 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 255608/771668 bytes (33.1241%)
- Assembly fallback: 616 routines / 484096 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800CA040_candidates.cpp` SHA-256: `cc06e406ef4b47ef89831339341541e3384082c303a592d50da6bb25c4238008`
- `research/func_800CA040_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800CA040.py` SHA-256: `3ba279c9632d63497e2c7b6f0c7299cd1e7ca520757708401931e48cff9ff69c`
- `tools/build_original.py` SHA-256: `1642f29dab96c6e8904457704f72925900770d8db4efc5de0ec6e2c51a4ee750`
- `tools/build_full_game_inventory.py` SHA-256: `e1c4b7ee64974ac82b765a71ce3dec3cf010be51a8d6e8d086438b17a6c41e4d`
- `build/research/func-800ca040-verification.json` SHA-256: `2c867b854f9f5a4d2c1fb3a9b4ed632b602c3d055ad0663606e42ca11215cc37`
- `build/original-build/original_recovered_all.o` SHA-256: `33ed89fea0b8dd7f0471e9ee6b9826812d2534f0a430648bd5208434f3da092e`
- `build/original-build/original_build_manifest.json` SHA-256: `0a7d28f74d9996836e89a0820cdc7f784c5de039c26e9bd3766a0bceccf19afb`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `57804453687391fbf9da8ce8affc98aaac3737d2c28cd0887a49044e1f07ad3b`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `cc9a7fa10cecce16ba272d4531ac238224edf03cb36d23d98b573512267c0b38`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `28a39cea21781e69651d283dff14a9e61cc6177b2c9de76f4025b32c7f72b5db`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
