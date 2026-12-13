# Whole-Game Decompilation Checkpoint 189 — 2026-10-19

## Completed

Recovered and integrated `func_800CB93C` (68 bytes), an interrupt-protected setter for the front-end runtime value at `0x80259E30`. It reads and returns the previous global value, disables interrupts, stores the supplied value, and restores the prior interrupt state. DOL differential verification passed 256 calls across varied old and new values; it checked the returned value, stored global, stack, SDA register, callee-saved GPRs, and final MSR. It uses the original verified `OSDisableInterrupts` and `OSRestoreInterrupts` routines. Original-source relocatable build, inventory, and 13-input reconciliation succeeded; the full DOL is not matching yet.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1405
- Verified code: 275632 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 255216/771668 bytes (33.0733%)
- Assembly fallback: 621 routines / 484488 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800CB93C_candidates.cpp` SHA-256: `96c982cbdf0f76d6f6a09ce638a1e54cf977256917f47967be8cf948b99c4572`
- `research/func_800CB93C_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800CB93C.py` SHA-256: `f078e5351bddaf46c5768552effbca38c2a1ef333654dca07fc7691abe895eb1`
- `tools/build_original.py` SHA-256: `1a0fbf550037385a748b036c6767a17b4693b6a8e45931af81d2ed72b69ccdc8`
- `tools/build_full_game_inventory.py` SHA-256: `a1ff8f5b837614ec82d45a38e4bc26263328f241c5e15e6b6008e3da8a28f555`
- `build/research/func-800cb93c-verification.json` SHA-256: `6053c1146f3cfb6f3cd6362bbd14a069f7da55d134070f4a03260bcba734ed10`
- `build/original-build/original_recovered_all.o` SHA-256: `1fd75656260162d1dc219e6513452c1675f0c1d37a474db1133724e25e567385`
- `build/original-build/original_build_manifest.json` SHA-256: `22808924fc8a2116aac6e4c710599492edcc2e6f0bc5bceebd3e869c71760560`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `24a61021ba7b9d3fdd152abab92a3f54dc2fa186d867f96e182145f292761290`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `2a6dd1428ec61a515097299d5c769a22882e8870ffcfe363b2cbbfd9c2053e50`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `5f9240feea3dd9c94ce05d0eabdfa155bb5692464e7b72c2a840e5826ee0eaa0`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
