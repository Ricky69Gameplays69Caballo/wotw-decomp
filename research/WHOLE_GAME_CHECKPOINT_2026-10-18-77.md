# Whole-game decompilation checkpoint — audio handlers and renderer scan

## Audio parser

Opcode 3/4 candidates and their DOL verifier were added in checkpoint 76.
The 156-case mapped-RAM fixture passes; opcode-4 ARAM-resident source and
copy-failure fill behavior remain outside evidence. The parser parent
`func_8007D2FC` remains a 2,112-byte assembly fallback.

## CEnvironment renderer path

Added `research/environment_render_paths.cpp` and its dedicated linker script
for the path through `RenderObjects__12CEnvironment` (`0x80033568`) containing
one ordinary status-1 or status-2 transform and otherwise inactive slots.
Across 64 paired DOL fixtures, these active objects span all 50 possible slot
positions. Status-2 fixtures exercise the piecewise animation curve, the sine
table, the event-type-6 secondary factor, and near-zero clamping. The rotation
and matrix helpers execute from the original DOL; lighting and render-list
callbacks are captured. The verifier
`tools/verify_environment_render_inactive_slots.py` compares callback
order/arguments, the full `0x60000`-byte environment region and stack pointer.

This is path-only evidence. Other active transform statuses, status-6 shadow
rendering, event geometry replacement, and counted subobject paths are not
covered. The 2,880-byte parent renderer remains assembly-backed and receives
no routine or byte credit. The broader static map is
`research/c_environment_render_map.md`.

## Build and coverage

All six audio verifiers passed after the shared source change (1,408 combined
cases), and the renderer scan verifier passed 64 cases. The original-source
114-module relocatable bundle builds successfully. Inventory remains 2,381
functions with 1,361 verified (270,176 bytes; 32.3663% of game-specific code),
665 assembly fallbacks (489,944 bytes), and 355 SDK/runtime functions
(172,972 bytes). Reconciliation passed all 13 inputs. The relocatable artifact
is not a matching DOL, and there is no whole-game boot/play validation.

The pristine DOL SHA-1 remains
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next work

Continue the audio command error/status routes and remaining handlers, then
extend the renderer into its ordinary transforms and shadow path before
event-geometry and subobject routes. Continue `func_80031FBC`, terrain
collision/movement, combat, battle lifecycle, frontend, audio/runtime and
executable data/layout work. See `NEXT_STEPS.txt` for the whole-game backlog.
