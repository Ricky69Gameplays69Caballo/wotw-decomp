# Whole-game decompilation checkpoint — callback-record loop back edge

## Recovery increment

Added `FrontendWidgetRecordLoopBackEdgePath` to `research/frontend_record_paths.cpp` for the two-instruction tail of `func_800CECA8` at `0x800CFCA0-0x800CFCA8`. It advances the record pointer by `0x60`, decrements PPC CTR with 32-bit wrap, and selects the loop-body target `0x800CECDC` when CTR remains nonzero or the post-loop target `0x800CFCA8` when it reaches zero. `tools/verify_frontend_record_loop_edge.py` passes 645 pristine-DOL comparisons including CTR boundaries, zero, wraparound, and randomized 32-bit address/counter states. This is path-only evidence: the full 64-record loop and parent function remain unrecovered.

All 13 frontend callback path reports pass against the current shared source hash, totaling 343,841 comparisons. The previous 12 segment checks were rerun after the source change. The loop-edge report is hash-bound to the DOL, C++ source, linker script, verifier, and ELF.

## Current inventory and build

The original-source relocatable build succeeds with 120 modules. Inventory generation and 13-input reconciliation succeed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). Path-only evidence yields no function or byte credit. The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment changed `research/frontend_record_paths.cpp`, `tools/build_full_game_inventory.py`, and added `tools/verify_frontend_record_loop_edge.py`. It generated/updated its report and shared ELF, reran the 12 existing frontend callback path verifiers, rebuilt the original-source bundle/manifest, refreshed the full and reconciled inventories, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Recover and verify the full 64-record loop, including setup at `0x800CECA8`, per-record state/mode branches, common sample conversion, CTR/pointer state across iterations, and sound-volume adjustment at `0x800CFCA8-0x800CFD10`.
2. Finish the remaining mode-3 processing and caller integration in `func_800CECA8` without claiming the function until its full behavior and register/memory effects are differential-tested.
3. Continue broad whole-game recovery across frontend progression, arena events, collision/movement, engine main loop/bootstrap, audio/runtime, and executable data/layout.
4. Rebuild and reconcile after each substantive increment; preserve path-only versus whole-function accounting.
