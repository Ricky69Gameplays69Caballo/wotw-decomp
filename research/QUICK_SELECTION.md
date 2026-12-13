# Quick selection controls

`port/quick_selection.cpp` continues destination 11 beyond the CPU match-setup
routines in [QUICK_MATCH.md](QUICK_MATCH.md). It reconstructs six more routines
and connects their real update sequence to Start/back/modal processing. This
code executes as native Windows C++; original PowerPC execution is confined
to the separate verification tools. The complete selection screen, character
changes, match loading and gameplay remain unfinished.

## Recovered paths

| Original address | Native function |
| --- | --- |
| `0x8001fd74` | `disconnect_quick_pads` |
| `0x80020234` | `select_quick_grid_control` |
| `0x800204ac` | `position_quick_marker` |
| `0x80020130` | `update_quick_grid_selection` |
| `0x8001fc18` | `update_quick_readiness_label` |
| `0x8001facc` | `update_quick_selection` |
| `0x8001ea6c` | `process_quick_selection`, integrating the six helpers |

`QuickSelection` represents all 51 controls in the original initialized linked
order, with indices replacing pointers. The existing eight/ten-control menu
protocols retain their layouts. Each control stores its common visibility,
eligibility, selection, position, alignment, suffix, pulse and color fields;
the specialized character/slider/animation state is still pending.
Alignment and suffix meanings apply to label/button controls. Values at those
offsets in other widget types are retained for comparison, without assigning
them label semantics.

The development API `--serve-quick-selection` accepts a big-endian state record
for repeatable comparisons. It is used by `tools/verify_quick_selection.py`;
it does not open an interactive selection screen. Its seven operations are
disconnect, select grid control, position marker, refresh grid selection,
refresh readiness, update controls, and integrated top-level process.

## Controller disconnects and shared selection

Connection status zero hides the player's cursor marker, resets the grid
position to that player's column and row 1, and clears the stored current
control's selection flag. It keeps the stored control index. HUMAN type 0 and
that slot's tag owner type `player + 3` become CPU type 1, with suffix 118.
Other types remain unchanged. A nonzero connection status shows the marker;
cursor movement and grid refresh separately require status exactly 1.

Explicit selection checks the target's enabled word. Visibility and blocked
flags do not prevent this operation. In per-player mode, the old control loses
selection and the requested player's stored index changes. Shared mode clears
selection across the complete 51-control chain and changes slot 0 instead.
Disconnect and marker placement still read each player's separately stored
index. These behaviors follow the original virtual select/get implementations.

The grid-refresh wrapper queries the current pad's Left/Right/Down/Up keys
with short circuiting. When a direction is pressed it selects that player's
grid target, then reselects every connected player's target in pad order, even
on idle frames. It positions only the requested player's marker. If several
players share a control, the final selected flags depend on this exact order.

## Marker positioning and readiness

Markers occupy different corners for pads 0..3. Positioning distinguishes
the mode button, Back button, character and bottom widgets, type/team labels,
and the intermediate controls rooted at `+0x377c`. It preserves the original
single-precision fused multiply-add operations, alignment-dependent offsets,
and additional horizontal/vertical padding. A null or unrelated current control
leaves marker coordinates unchanged. This helper does not change visibility.

The readiness label at `+0x6110` uses the recovered readiness calculation.
An accepted setup pulses and receives RGBA words `(249,101,30,127)`; a rejected
setup stops pulsing and receives `(64,64,64,48)`. Refreshing this label does not
open a modal or change the stored rejection reason.

The full control update first handles disconnects, then calls cursor movement,
grid selection/marker positioning and widget input for each pad in order. A
widget result of destination 4 returns immediately, without updating the mode
title or readiness indicator. Otherwise those two helpers run after all pads.
The integrated top-level process uses that actual sequence before Start/back
checks and the original match packing behavior.

## Explicit remaining boundaries

The legacy selection API keeps `0x80020978` as a dispatcher boundary. Its
fixture supplies destination 4 or 11 independently for each pad, with ordered
calls recorded as effect 13. The separate native widget API now executes the
dispatcher, mode/type/team/value handlers and team-image refresh. Character
cycling and bottom-widget changes remain narrower boundaries. See
[QUICK_WIDGETS.md](QUICK_WIDGETS.md).

The linked-control animation walker `0x80014408` also remains an explicit
boundary in the integrated process. Controller queries, sound requests and
input-enable changes are recorded rather than accessing physical hardware.
Aurora has not been integrated. These CPU routines are independent of the
eventual graphics/input backend.

## Verification

The verifier executes the real original select/get methods, disconnect,
marker arithmetic, grid refresh, readiness and update bodies. Integrated process
comparisons also execute the complete original pack routine. The entire 0x6458
object is checked for unexpected writes, with object/frontend/global canaries
and complete frontend comparison. The original 51-control chain is extracted
from constructor/init execution rather than copied from the native tables.

Coverage includes every grid target on every pad in shared/per-player mode,
enabled/disabled targets with independently varied visible/blocked flags,
all controls and null cursors for marker positions, every type byte across
all sixteen disconnect masks, unusual connection statuses, simultaneous
directions, early widget returns, popups, Start/tournament paths, and a
stateful update/process sequence. Rejected requests echo the input atomically.
Results and source/executable/asset hashes are written to
`build/pc/quick-selection-verification.json` and validated by the full runner.
The passing focused run compares 14,816 calls: 4,352 disconnect, 352 explicit
selection, 2,496 marker, 1,408 grid refresh, 2,560 readiness label, 1,622 update
and 2,026 integrated process calls. It checks 111,144 ordered effects, 1,024
stateful steps, destinations 4/11/12/16, and fourteen malformed requests.
The full runner also passes the existing RNG, event, asset, texture, font,
frontend, navigation, mode, Options, Fight Settings, Audio and Quick match
suites for the same executable. Its log is
`build/research/selection-continuation-run.log`.

Next work is character cycling and bottom-widget changes, followed by the
linked animation walker, complete selection rendering and original entry
behavior. Current interactive preview screens remain mode, Options, Fight
Settings and Audio.

The dispatcher's direct handler entries provide concrete recovery targets:

| Original address | Role identified from dispatch and object accesses |
| --- | --- |
| `0x80020bb4` | Mode choice; calls type/team suffix and team-image updates |
| `0x8002103c` | Character widget; calls cycling at `0x8001288c` / `0x80012988` |
| `0x80021178` | Player type; queries controller connections |
| `0x80021604` | Team choice; calls team-image refresh at `0x8001fc80` |
| `0x80021850` | Intermediate widgets rooted at `+0x377c`, `+0x3a38`, `+0x3cf4`, `+0x3fb0` |
| `0x8002195c` | Bottom widgets rooted at `+0x426c + n*0x740` |

The dispatcher initially tests key IDs 7 and 8. Their host input mapping remains
unconfirmed; no physical button names are inferred from those numbers alone.
Recovered handler behavior is documented in [QUICK_WIDGETS.md](QUICK_WIDGETS.md).
Character/costume handlers and their reset/cycling are now recovered in a
further API continuation; see [QUICK_CHARACTERS.md](QUICK_CHARACTERS.md).
