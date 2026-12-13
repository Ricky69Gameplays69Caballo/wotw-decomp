# Whole-game decompilation checkpoint — CEnvironment renderer mapping

## Current verified state

This increment adds a static reverse-engineering map for `RenderObjects__12CEnvironment` at DOL `0x80033568..0x800340A7` (2,880 bytes), stored in `research/c_environment_render_map.md`. The map records its 50-slot object loop, status dispatch, event-specific geometry replacement, matrix construction/scaling, two counted subobject groups, shadow path, renderer calls, and memory fields.

No candidate implementation or verifier was added, so this analysis receives no function/byte coverage. The verified inventory remains the preceding checkpoint's 2,379 routines, 1,356 verified, 269,700 total verified code bytes (249,284/771,668 game-specific bytes; 32.3046%), 668 assembly fallbacks, and 355 SDK/runtime routines. No build, reconciliation, or differential test was run in this mapping-only increment.

## Next

Decode the event geometry selection table and the transform animation constants, then implement and differentially verify the renderer by status/event path. In parallel after this bounded renderer work, recover `func_80031FBC` and remaining CEnvironment object/event processing. Continue broad whole-game recovery and preserve the distinction between readable source verification and original DOL matching. See `NEXT_STEPS.txt`.

## Limits

The target DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. This mapping does not change the original build, baseline manifest, or verification count. The legacy compiler remains unlocated; original-source bundle is relocatable and is not a matching DOL.
