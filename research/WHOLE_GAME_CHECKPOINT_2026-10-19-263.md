# Whole-game checkpoint 263 — kitchen geometry/counter path

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery

Recovered the next `Process__10CKitchenSE` path as readable C in `research/kitchen_geometry_counter_path.cpp`: the global scene-state gate, active geometry cursor initialization/traversal, per-row halfword decrement, 60-step phase wrap, 0x30 frame increment, and 30-tick effect selection. The original path starts at `0x8006EF3C` and exits to `0x8006F00C`, `0x8006F040`, or (when scene state is active) `0x8006F09C`.

This is path-level evidence only; it receives **no function or byte coverage credit**. `func_800B1B00` and `func_800B1EC4` are intercepted identically, with geometry pointer/mode and cursor traversal compared; helper internals and the effect-creation call are not part of this claim. The full 2,404-byte `Process__10CKitchenSE` remains assembly-backed.

## Verification

`tools/verify_kitchen_geometry_counter_path.py` compared the candidate with the pristine DOL in **576 cases**, covering scene gate flags, geometry indices, phase/timer boundary values, cursor batches and randomized row data. Result: **PASS**, `build/research/kitchen-geometry-counter-path-verification.json`. Report SHA-256: `90D8788419BAA534264BEB4602E8692DEB1E96B4BDDEB716466CDAE4DB40CA75`. Candidate source SHA-256: `891451854AEE9BFCD0B7CF44748B33D5BA984ED8B9EE67B0815970CBACDE39A8`. Candidate ELF SHA-256: `21195A1831E9EC912C0785B96EF0BBF5D5F012A626A7D51669418BD554FA8389`.

The preceding water-mesh path remains verified in 576 cases. The kitchen renderer verifier was rerun after inventory metadata changed and passes **1,536** cases; latest report SHA-256: `A30AF663786F1C159DF87808721968035EE29C154BEDD66482DF3A00424BDC2B`.

## Build and inventory

The original-source relocatable build succeeds with **213 source modules**; combined object SHA-256: `797AC6CAA7777B43FD9B23A18A1F4C1E2F839B47140B51AA482B064686306DDF`; build manifest SHA-256: `8D921978A869FDDC04DF4683633B56C7168800AFCD28678A04B237047BFB145D`. Inventory refresh and 13-input reconciliation pass. Coverage remains **1,481/2,385** verified routines; **293,496** verified bytes including 20,416 SDK/runtime bytes; **273,080/771,668** game-specific bytes (**35.3883%**); **549** assembly fallbacks / 466,624 bytes; 355 SDK/runtime routines / 172,972 bytes. These totals do not credit the path segments.

The full DOL remains nonmatching. No boot or gameplay validation was performed. `BASELINE_MANIFEST.json` is preserved. This workspace is not a Git checkout.

## Changed paths

- `research/kitchen_geometry_counter_path.cpp`
- `research/kitchen_geometry_counter_path.ld`
- `tools/verify_kitchen_geometry_counter_path.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/kitchen_geometry_counter_path.o` and `.elf`
- `build/research/kitchen-geometry-counter-path-verification.json`
- `build/research/kitchen-render-verification.json` (refreshed)
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-263.md`

## Continuation

The whole-game objective remains unfinished. Continue recovering the remaining kitchen process paths beyond `0x8006F040`, including effect creation, texture reset, geometry animation, freeze transitions, player sweep, audio/camera paths, and full-entry ABI composition. Then move to other arena events and remaining gameplay, player, battle, engine, frontend, audio, SDK/runtime, data-layout, and linker work. Keep path-level evidence distinct from function/byte credit and full-binary matching.
