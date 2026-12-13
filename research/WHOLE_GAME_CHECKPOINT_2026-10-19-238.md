# Whole-game checkpoint 238 — renderer resource-class wrapper

Recovered and integrated `func_800C52F8` (92 bytes). It maps the texture and palette presence flags to renderer resource classes 20/25 or 1/15, then forwards the resource node and selected class to `func_800CA508`.

The new pristine-DOL differential verifier passed 2,883 cases. It exercised zero and nonzero values for both flags, signed and arbitrary bit patterns, and null/non-null node pointers. The verifier compared the actual arguments reaching `func_800CA508`, preserved GPR/FPR state, stack pointer and return address. It intercepted the callee at the call boundary; its list mutation is outside this wrapper's claim. The existing engine verification report records 64 independent `func_800CA508` cases.

Static mapping of `func_800C316C` found five uses: three pass `has_texture=1` and therefore select class 20 or 25 based on the palette pointer; two pass `has_texture=0` and select class 1 or 15. All five continue through renderer resource setup. The surrounding 3,448-byte event-resource dispatcher remains assembly-backed and its full format branches have not yet been behaviorally verified.

The original-source relocatable build passed with the new C candidate included. Inventory refresh and 13-input reconciliation passed. Inventory: 1,456/2,385 catalogued functions verified; 286,208 total verified bytes including 20,416 SDK/runtime bytes; 265,792/771,668 game-specific code bytes (34.4438%); 574 assembly fallbacks (473,912 bytes); 355 SDK/runtime routines (172,972 bytes). This is a nonmatching relocatable object and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. The whole-game objective remains in progress.

## Evidence hashes

- `research/func_800C52F8_candidates.cpp`: `39c222d9a61d5c06740146e3a15c2e27490f63e9b3e8f7f048e92d1bbc53613f`
- `research/func_800C52F8_candidates.ld`: `36f6bdb05db7b7321d05cdc0bdf8030cfae7dc2f33b7d7b6a2571682cc779ec8`
- `tools/verify_func_800C52F8.py`: `2f295ba8e96f2db8dee0319fdea256dddafdd2b36d7c92d2479ea426b6855203`
- `tools/build_original.py`: `965d7d715e1e1f8cbe6eb7c24a22bc906def58a10a2b5b27ccad93dd29481192`
- `tools/build_full_game_inventory.py`: `84c3bb896ba69cf938805dcbb4b9305e4e76f0b5b5779c667c893d4a17ffc5f7`
- `build/research/func-800C52F8-verification.json`: `539ed4a455031f3f267369b56ca7522db48a591960b99738936c1e320ba3950f`
- `build/original-build/original_recovered_all.o`: `df25d26cf7815bb7a2df7def73a527b01cfa23d00a065a388f91ae2283114076`
- `build/original-build/original_build_manifest.json`: `8f3c767881e1d9e4699e344e8e1d071bb4609245fecbc6886b987872fe2f7405`
- `research/FULL_GAME_PROGRESS.json`: `a581993d76e7fbe5b9c4b3f55af79c584371a5cbc211e8493bc3b98b4ad50808`
- `research/MERGED_DECOMP_PROGRESS.json`: `bde77c8ae4a5ba09740999896d5512ace8cd804d0f0cebf9b7d0405f7c44b6a0`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`; SHA-1 matches the expected GTJE5L revision 0.

## Checkpoint file list

Changed or created: `research/func_800C52F8_candidates.cpp`, `research/func_800C52F8_candidates.ld`, `tools/verify_func_800C52F8.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`, `build/research/func-800C52F8-verification.json`, the relocatable build outputs and manifest under `build/original-build/`, the refreshed whole-game and merged inventory reports, `research/WHOLE_GAME_CHECKPOINT_2026-10-19-238.md`, `NEXT_STEPS.txt`, and `WORKSPACE_STATUS.txt`. `BASELINE_MANIFEST.json` was preserved unchanged. This repository has no Git metadata, so a Git diff is unavailable; this list records the checkpoint delta.

## Next work

Continue recovering the resource dispatch in `func_800C316C`, starting with the handle allocator `func_800C4FBC` and its resource-record inputs. Then verify a complete supported event-resource format path through the `func_800BD8D0` caller. Continue broad recovery across gameplay systems and original DOL/data layout; do not treat this checkpoint as completion.
