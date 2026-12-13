# Whole-game decompilation checkpoint — frontend mode dispatch

## Recovery increment

Added `FrontendWidgetModeDispatchPath` in `research/frontend_record_paths.cpp` for the per-record flag/mode selector from `0x800CEDEC` to its selected continuation. When record flag `0x40000000` is clear, it preserves the incoming `r6` and branches to `0x800CF9C0`. When set, it loads the global mode and routes mode 0 to `0x800CEE18`, modes 1-2 to `0x800CF204`, mode 3 to `0x800CF640`, and other signed values to `0x800CF9A4`. The path also preserves the masked flag result and `r6` at each join. `tools/verify_frontend_mode_dispatch.py` passes 2,285 pristine-DOL cases, including every individual flag bit, combined flags, signed mode boundaries and randomized combinations.

All 15 frontend callback path reports pass against the current shared source hash, totaling 351,246 comparisons. All 14 prior paths were rerun after the source change. The dispatch, loop edge, and post-loop volume ramp remain path-only; `func_800CECA8` is still assembly-backed, and these paths receive no whole-function or byte credit.

## Current inventory and build

The original-source relocatable build succeeds. Inventory generation and 13-input reconciliation succeed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). Path-only evidence yields no function or byte credit. The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment changed `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_mode_dispatch.py`, generated its report, reran all 14 prior frontend path verifiers, rebuilt the original-source bundle/manifest, refreshed the full and reconciled inventories, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Connect the entry preamble and 64-record counted loop at `0x800CECA8` to the verified dispatch, per-record update, mode sample, conversion, and loop-edge segments. Compare full state across all iterations, including active/inactive record slots and CTR/pointer progression.
2. Integrate the post-loop volume selector ramp and ordered stereo AI call effects into the full callback function.
3. Recover any remaining mode-3 processing and caller behavior. Keep the parent assembly-backed until full routine behavior and register/memory effects match the pristine DOL.
4. Continue broad whole-game recovery across frontend progression, arena events, collision/movement, engine main loop/bootstrap, audio/runtime, and executable data/layout.
