# Whole-Game Decompilation Checkpoint 187 — 2026-10-19

## Completed

Recovered and integrated `func_800CD000` (72 bytes), a front-end ring-slot allocator. When its runtime-enable global is zero it returns null and leaves the index alone. Otherwise it returns `base + old_index * 0x38` and stores `(old_index + 1) % capacity`. The DOL differential passed 256 cases, covering disabled state, varied positive capacities, wraparound and unsigned index overflow. It compared return values and all four relevant globals, with stack, SDA and callee-saved GPR checks. The original-source relocatable build succeeded, inventory credited the complete routine, and 13-input reconciliation passed. No matching DOL has been produced.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1403
- Verified code: 275488 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 255072/771668 bytes (33.0546%)
- Assembly fallback: 623 routines / 484632 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800CD000_candidates.cpp` SHA-256: `d450d78bc5a4122ce3b7679c8e0a335dc50008eb1e184f45692118cec4d7afce`
- `research/func_800CD000_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800CD000.py` SHA-256: `09c4580d65810bc1cc8b15ab5bd0651a235b95128ea69b3aba54629fd814a17e`
- `tools/build_original.py` SHA-256: `c539cdd8a985e8573bb985e318e62f049bc4a72d1642bdb56772858d1f2a8d0a`
- `tools/build_full_game_inventory.py` SHA-256: `a8e0345cdcff45b3becee62ff7788fc8ec2490390707e30ca08d63a973cc244a`
- `build/research/func-800cd000-verification.json` SHA-256: `c91905bec527f5ffd415fc861484e8da6f3aee493f5c9ed321fe4c3f83a32a35`
- `build/original-build/original_recovered_all.o` SHA-256: `5d83aa07899e2940d4ec001e0113d0f05c87752d66aea24033d9f2db18699d54`
- `build/original-build/original_build_manifest.json` SHA-256: `4399a56b4f18150623a6b43b160ee828857df3b401384b8a4747f31512ed06f8`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `3ec444d0933cc69eed95b7f36f3bdc5270decfd0d3572126b5a7670243fc78ec`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `a5329c67a6fb70d2f3a70c300aa773d33984407b22c36e87e888769352077042`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `e9bc73c7ee53adca56f022255e32ee1843902a9c3dd7279866ba09b819059ffd`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
