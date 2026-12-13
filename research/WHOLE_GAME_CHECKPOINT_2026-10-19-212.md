# Whole-Game Decompilation Checkpoint 212 — 2026-10-19

## Completed

Added a readable candidate for the queue-classification and insertion block of `PSR_ClipAndAddObjectToRenderList`, from DOL `0x800B8BD8` through return join `0x800B8D20`. It selects queues using actor flags and the renderer record's category flag and byte, enforces the relevant 3000-entry limits, stores the renderer record pointer, updates queue counts, and fills the parent fallback pointer when no child is present.

Differential verification passed 720 pristine-DOL cases. It compared the return register, all six queue counts, the parent fallback field, and 0x7000 bytes in each of five queue arrays across actor categories, special-category flags, record byte values, child presence, count boundaries and distinct initial patterns.

The leading admission gate from `0x800B8B78` also remains verified for 96 scenarios. Both pieces are path-level evidence only and add zero routine or byte credit; the complete 460-byte `PSR_ClipAndAddObjectToRenderList` remains assembly-backed.

The original-source relocatable build succeeded, inventory refreshed, and 13-input reconciliation passed.

## Whole-game inventory

- Catalogued routines: 2384
- Complete verified routines: 1427 (278,252 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 257,836 / 771,668 bytes (33.4128%)
- Assembly fallback: 602 routines / 481,868 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/renderer_object_classification_path.cpp`: `ecfafe73708c353d1e318bf4be7a546207a5616964046b3007a7117c5c2b4fc2`
- `research/renderer_object_classification_path.ld`: `76945cbe7f3be5a97c31f602d9859b569fd5c83a1d932abceab98992c6ad058d`
- `tools/verify_renderer_object_classification_path.py`: `0988eca4bd1c740f8a19dd040fe038f5bc03c04ec54f835039bb0a26319fd4ca`
- `research/renderer_clip_admission_path.cpp`: `2fda45d72544e3e28932617f596b13feb5692902e8f285a39c9c1e93c9f9b1fa`
- `research/renderer_clip_admission_path.ld`: `a7c4825c321e5accc437ed50cf80bed68494c372278e210e797db18c274b6feb`
- `tools/verify_renderer_clip_admission_path.py`: `023838f2928a5b18be1f1fa494aa77ac5006acb5f33d8a867ab3d415371d3c41`
- `tools/build_original.py`: `7469aff9303cf059b33dd4d2e4058039f075c4ad8b5b8ce2d64916f9bdceba26`
- `tools/build_full_game_inventory.py`: `769dddd040b049a92023bd9cfbcfea9a9e90923e14bc9b0f1b64e991621d496b`
- `build/research/renderer-object-classification-path-verification.json`: `f1231ae14ad5bbfb0f39123c37032a34b33bafea2ebcc78fd587488f7c1a1fe8`
- `build/research/renderer-clip-admission-path-verification.json`: `1db30b2673b13624101d444bee98e13ec02903f9d351f33f61dfdf3bb20d4355`
- `build/original-build/original_build_manifest.json`: `c65c0df30361e8e1d1534da8d7427dcbce127d725d0c94c63f7630df50d60566`
- `research/FULL_GAME_PROGRESS.json`: `698f0f80fa4102fa150a26b690fc13e941f487a5e0fd6c1b1e15e68e975de99a`
- `research/FULL_GAME_PROGRESS.md`: `fc3c0a3d2e6a28e08a26bef729576b675dcbf228943bbc6569dba3fdcab3857c`
- `research/MERGED_DECOMP_PROGRESS.json`: `386911e4038780d04a2fe43f808867f286e4a75630c7a810360965cc359044ad`
- `research/MERGED_DECOMP_PROGRESS.md`: `49cbbb436c5b2177fbc9c4b48d63accfa391a204d6109cf8a6a421531fc53859`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue recovering later render-list branches from realistic renderer state, and continue the full-game backlog across combat, collision/movement, engine, arenas, frontend, audio, SDK/runtime, data layout and original build/linking.
