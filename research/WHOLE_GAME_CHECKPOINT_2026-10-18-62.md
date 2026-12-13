# Whole-game decompilation checkpoint — 2026-10-18 renderer preset binding

## Recovered code

Added readable `func_800B6DC8` for DOL address `0x800B6DC8` (64 bytes) in `research/engine_candidates.cpp`, registered in renderer batch 20. It stores the active render-state pointer at `0x801887C8`, loads the fixed scalar from `0x800F7FA8`, and calls the original `func_800B8524(2, 0, preset, preset, preset)` projection helper. The helper is explicitly inventoried as a dependency and remains assembly-backed.

Four DOL-versus-C cases exercised the full candidate with the original projection helper on both sides. The renderer verifier passed 277 functions and 58,949 total calls. Its engine harness compared ABI-preserved registers, writes, callbacks, MMIO traces, and modeled paired-memory effects. This verifies the caller's behavior in the tested renderer fixtures; it does not recover the 632-byte projection helper.

## Build and current inventory

The 112-module original-source relocatable bundle rebuilt successfully and includes `engine_candidates.cpp`. Reconciliation checked 13 inputs; the gameplay audit reports no stale inputs.

Inventory: 2,379 routines; 1,350 verified routines, including 20,416 verified SDK bytes; 245,172/771,668 game-specific bytes verified (31.77%); 5 unverified candidates (3,636 bytes); 669 assembly fallbacks (490,896 bytes); 355 SDK/runtime routines (172,972 bytes). Verified total-code coverage, including SDK, is 27.52%. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

The original build is relocatable, not a matching DOL. No boot/play validation was performed. Full readable recovery and original binary matching remain incomplete.

## Refreshed evidence

- `build/research/engine-verification.json`: passed, 277 functions / 58,949 calls; `func_800B6DC8`: 4 calls.
- `build/original-build/original_build_manifest.json`: success, 112 modules.
- `research/FULL_GAME_PROGRESS.json` / `.md` and `research/MERGED_DECOMP_PROGRESS.json` / `.md`.
- `tools/reconcile_decomp_progress.py`: 13 inputs checked, 31.7717% verified game-specific code.

## Next work

Continue broad whole-game recovery. The immediate renderer dependency `func_800B8524` remains an assembly fallback; its earlier exploratory candidate did not pass and must not be counted. Also continue the outstanding `func_8004AE64` type-6/navigation paths and `func_8004AFAC` after `0x8004B59C`, then prioritize other high-impact gameplay and lifecycle systems from the global backlog.

## Evidence hashes

- `research/engine_candidates.cpp`: `5fed5efbd3e14f8f6441a343b1e4607d316c6704349a47f1a9d2dfd957ee960e`
- `research/engine_batch_20.json`: `733ec365d5b11b223c0ede36400243286ce69ea8def468a777703b5d66bf1f7b`
- `tools/verify_engine.py`: `e32ec7c39c0ee928a30a43446a3a2b12030e653a6b549e6af0e2e64ab8eb8424`
- `tools/engine_evidence.py`: `9eed53aa5cd6600c44fd7b8be1a2f68c1ee4319dc1dc75b65667c44376b0f5c5`
- `research/FULL_GAME_PROGRESS.json`: `98e875771d9149c2f88b15c9fee5dbda668942e96943094978ce83159ed957e2`
- `build/research/engine-verification.json`: `8d75c26796d0d0af44e64d21b52e32b6a7de5867536795c052e2809a800afa06`
- `build/original-build/original_build_manifest.json`: `50ef1d8731ec56b88ab8ed919940da309753c91ec96c90be445fa79ec34b61c9`

`BASELINE_MANIFEST.json` was preserved. Changes for this increment: `research/engine_candidates.cpp`, `research/engine_batch_20.json`, `tools/verify_engine.py`, and `tools/engine_evidence.py`; progress and checkpoint files were refreshed.
