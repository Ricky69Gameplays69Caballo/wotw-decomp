# Whole-game decompilation checkpoint — ordinary environment renderer paths

Extended the `RenderObjects__12CEnvironment` path candidate in
`research/environment_render_paths.cpp` to handle ordinary statuses 1, 2, 3,
4, and 9. All other slots in the fixtures carry no-op statuses. Status 2
reproduces the piecewise animation curve and sine-table factor; status 9
reproduces its linear fade. Event type 6 applies the second matrix-axis factor,
and both primary and secondary scales receive the DOL near-zero clamp.

`tools/verify_environment_render_ordinary_statuses.py` passes 250 paired DOL
cases. Each of the five statuses appears once at every one of the 50 slot
positions. The harness runs the original rotation/matrix routines and captures
lighting and object-submit calls; it compares full environment memory and
stack state. This is still partial path evidence: statuses 5/6/7/8/10/11/13,
event geometry selection, shadow rendering, and counted subobject groups are
not covered. The 2,880-byte renderer remains assembly-backed and receives no
function or byte credit.

The renderer behavior map is `research/c_environment_render_map.md`. The
original-source 114-module relocatable bundle builds; the whole-game inventory
remains 2,381 functions with 1,361 verified (270,176 bytes; 32.3663% of
game-specific code), 665 assembly fallbacks (489,944 bytes), and 355 SDK/runtime
functions (172,972 bytes). Reconciliation passes 13 inputs. The bundle is not a
matching DOL and has no whole-game boot/play verification.

The pristine DOL SHA-1 remains
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

Next: complete the remaining ordinary statuses and state-6 shadow path, then
event geometry and counted subobject groups. Continue the audio command
handlers and broader gameplay, arena, frontend, runtime, and binary-layout
work. See `NEXT_STEPS.txt` for the active whole-game backlog.
