# Whole-game decompilation checkpoint — frontend stream-volume ramp

## Recovery increment

Added `FrontendWidgetStreamVolumeRampPath` in `research/frontend_record_paths.cpp` for the post-loop section of `func_800CECA8`, from `0x800CFCA8` through the join at `0x800CFD10`. It compares the signed target and current selector values, moves the current selector one step toward the target, and captures the two ordered stereo volume arguments loaded from the stream table. Equal selectors cause no update or AI volume calls. `tools/verify_frontend_stream_volume_ramp.py` passes 5,120 pristine-DOL cases covering all selector pairs 0-63, randomized repeats, and both AI call arguments/order. External AI calls are modeled as captured argument effects; the SDK routines are not reimplemented by this path.

All 14 frontend callback path reports pass against the current shared source hash, totaling 348,961 comparisons. The 13 preceding segments were rerun after the source change. The two-instruction loop edge and post-loop volume ramp are recorded as path-only; the full 64-record loop and parent routine remain unrecovered and receive no function/byte credit.

## Current inventory and build

The original-source relocatable build succeeds. Inventory generation and 13-input reconciliation succeed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). Path-only evidence yields no function or byte credit. The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment changed `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_stream_volume_ramp.py`, generated its report, reran the 13 earlier frontend path verifiers, rebuilt the original-source bundle/manifest, refreshed the full and reconciled inventories, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Recover the full counted loop in `func_800CECA8`: reconstruct setup at `0x800CECA8`, 64-record initial cursor/count values, per-record mode dispatch and sample branches, current/snapshot flag state, and all memory/register effects across iterations. Join the verified body paths and loop edge only after full-iteration comparisons.
2. Use the verified post-loop ramp at `0x800CFCA8-0x800CFD10` as the loop exit continuation; integrate its global and AI call effects in the full-function candidate.
3. Recover the remaining mode-3 processing and caller behavior. Keep the enclosing function assembly-backed until the complete DOL routine is matched.
4. Continue broad whole-game recovery across frontend progression, arena events, collision/movement, engine main loop/bootstrap, audio/runtime, and executable data/layout.
