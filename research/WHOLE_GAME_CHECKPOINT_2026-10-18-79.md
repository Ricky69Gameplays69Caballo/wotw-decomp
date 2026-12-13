# Whole-game decompilation checkpoint — ordinary renderer and shadow paths

Extended the bounded `RenderObjects__12CEnvironment` candidate to statuses 1,
2, 3, 4, 6, and 9. `tools/verify_environment_render_ordinary_statuses.py`
passes 300 paired DOL fixtures: every status occurs once at each of the 50
object-slot positions, with all other slots inactive. Coverage includes the
status-2 animation curve, status-9 fade, event-type-6 secondary scale, near-zero
clamps, and the status-6 shadow call with the original shadow routine taking
its `+0xC8 == 0` early return. Matrix helpers and the shadow routine execute
from the original DOL; lighting and render-list submission are captured.

This remains path-only evidence. The renderer's event geometry selection
(statuses 5/7/11), full status-6 shadow rendering, counted subobject groups
(statuses 8/10/13), and mixed-object interactions are open. The 2,880-byte
parent remains assembly-backed, with no routine or byte credit. See
`research/c_environment_render_map.md` for the full path map.

The original-source 114-module relocatable bundle builds successfully. The
inventory remains 2,381 functions, 1,361 verified (270,176 bytes; 32.3663% of
game-specific code), 665 assembly fallbacks (489,944 bytes), and 355 SDK/runtime
functions (172,972 bytes). Reconciliation passes 13 inputs. The bundle is not
a matching DOL and whole-game boot/play verification is unavailable. DOL SHA-1:
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

Next: recover event geometry and subobject paths, then continue audio command
handlers, `func_80031FBC`, terrain collision/movement, combat, frontend,
runtime, and executable data/layout work. `NEXT_STEPS.txt` tracks the full
whole-game backlog.
