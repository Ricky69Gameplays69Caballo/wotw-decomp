# Whole-game decompilation checkpoint — frontend callback record update

## Recovery increment

Added `FrontendWidgetRecordStatePath` in `research/frontend_record_paths.cpp` for one record’s update pass inside `func_800CECA8`, from `0x800CECDC` to `0x800CEDEC`. It normalizes the pending bits at `record+4`, updates `record+0x3A` from either a 60-entry lookup table or a sentinel based on the signed value at `record+8`, and when the high snapshot bit is set copies nine halfwords from `record+0x3E` onward into the preceding halfwords. It returns local pending/snapshot flags that the surrounding function keeps in registers. The candidate is integrated in the original-source relocatable bundle.

`tools/verify_frontend_widget_record_state.py` passes 1,348 pristine-DOL cases. They cover the combinations of the three state bits, each valid table index 0–59, threshold values around -904 and 60, and randomized flags/record state. The report compares the full 0x80-byte record and both local flags at the branch boundary. This is path-level recovery only; `func_800CECA8` remains assembly-backed and receives no function/byte credit.

The previous complete frontend function `func_800BBEE4` remains reconstructed and verified. Whole-function inventory: 2,381 functions; 1,365 verified; 270,452/771,668 game-specific bytes (32.4020%); 661 assembly fallbacks (489,668 bytes); 355 SDK/runtime functions. The relocatable original-source build succeeds with 119 source modules. Reconciliation checks 13 inputs. The result is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue at `0x800CEDEC` through the frontend mode dispatch and interpolation loops; look for a larger coherent function reconstruction. Broaden into APP_Process and other uncovered systems, arena-event processes, runtime, and executable data/build layout.
