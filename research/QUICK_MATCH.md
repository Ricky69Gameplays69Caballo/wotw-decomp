# Quick Game / Tournament match setup

`port/quick_match.cpp` reconstructs six CPU routines used by frontend
destination 11. They run as native Windows C++, with the original GameCube
instructions used separately as a differential reference. The complete
character-selection screen and playable matches remain unfinished.

## Original object and initialization

The frontend owns this menu at `+0x30`, allocates 0x6458 bytes at
`0x80014ab0`, and calls constructor `0x800e2fa0..0x800e3200`. Its vtable is
`0x80190fb8`; initialization is `0x8001dc60`, entry `0x8001d9c4`, process
`0x8001ea6c` and rendering `0x8001ec98`.

`tools/trace_quick_match.py` executes the original constructor and complete
initialization. Shader lookup and texture dimensions are supplied from the
original `GFX/FE/FE.gmf` reader trace; controller connection queries are
explicit platform boundaries. Initialization is traced for all 16 connection
masks, with canaries around the complete object. This provides extraction
evidence; initialization is not yet reconstructed as native code.

| Object offset | Recovered role |
| --- | --- |
| `+0x20` | Mode button; suffix `+0xaa`, selector `+0xac` |
| `+0xb0` | Quick Game / Tournament label |
| `+0x13c` | Back button |
| `+0x8ac + n*0x8f0` | Four character-selector widgets |
| `+0x2f28 + n*0x90` | Four player-type bytes |
| `+0x3398 + n*0x90` | Four team-choice bytes |
| `+0x641c`, `+0x642c` | Four cursor columns and rows, 32-bit words |
| `+0x643c` | Four six-byte choice snapshots |
| `+0x6454` | Modal rejection reason |

Connected pads start as type 0, disconnected slots as type 1. Team choices
start at 0,1,2,3; cursor columns at 0,1,2,3 and rows at 1. Type 0 is HUMAN,
1 CPU, 2 OFF, and 3..6 identify a human controller for tag-team slots.
The initialized linked chain has 51 nodes, of which 30 are enabled. The 22
grid targets are contained in that chain; the additional enabled nodes are
image controls. Grid IDs 1 and 14 select the mode and Back buttons. IDs 2..13
cover the first three players' four rows; 15..18 cover the fourth player.
IDs 19..22 select the controls at `+0x426c + n*0x740`. Their full behavior is
still being recovered; the ID-to-widget switch is `0x80020234..0x800204ac`.
The native structure's defaults are a development fixture. Original boot,
controller polling, full selection-screen entry and saved settings are pending.

## Reconstructed routines

| Original address range | Native function |
| --- | --- |
| `0x8001f840..0x8001facc` | `quick_match_readiness` |
| `0x8001ecd8..0x8001f0c4` | `pack_quick_match` |
| `0x8001f0c4..0x8001f108` | `restore_quick_choices` |
| `0x8001fe7c..0x80020130` | `move_quick_cursor` |
| `0x8001fb50..0x8001fc18` | `update_quick_mode_title` |
| `0x8001ea6c..0x8001ec98` | `process_quick_start` |

### Match readiness

For mode 0/1 the game counts HUMAN and CPU slots and occupied team choices,
omitting OFF slots. It rejects no-human layouts first, then a single human
with no CPU opponent, then fewer than two occupied teams. For mode 2 it
requires two slots on each of two teams, at most two characters per human
controller, and all of a controller's characters on the same team.

| Reason | Original localized message ID | Trigger |
| --- | --- | --- |
| 0 | none | Accepted by the readiness routine |
| 1 | 206 | Start pressed by a CPU/OFF slot; checked in the process routine |
| 2 | 207 | No required human/non-CPU participant |
| 3 | 208 | Fewer than two occupied teams |
| 4 | 209 | One human and no CPU opponent |
| 5 | 210 | Tag layout is not two teams of two |
| 6 | 211 | A human controller owns more than two characters |
| 7 | 212 | A human controller owns characters on both teams |

Two original quirks are preserved. Tag readiness counts OFF slots and tests
whether any slot is non-CPU, including OFF, rather than testing only human
types. Mode bytes other than 0,1,2 return readiness 0. The PC protocol accepts
byte values for observation, while rejecting team indexes outside the original
tables (four entries normally, two for tag readiness).

### Packing and restoring choices

The builder snapshots character byte frontend `+0x56b + n*0x17` and the
bytes at `+0x564` / `+0x568` with the same stride. The latter fields have not
been assigned gameplay names yet. Only snapshot bytes 0,3,4 of each six-byte
record change; the other twelve bytes remain untouched.

Mode 0 assigns a separate team to each slot. Other modes use the chosen teams.
OFF slots are omitted; occupied teams are compacted in ascending order and
members retain source-slot order. Frontend `+0x5bc` receives the occupied-team
count and `+0x5be` receives 4. `+0x5cc` is 0 for mode 0/1 and 1 for mode 2;
other mode bytes preserve that word.

The output uses 0x17-byte team records rooted at frontend `+0x560`:

| Relative field | Values written by this builder |
| --- | --- |
| `+0 + member` | CPU flag, 1 for CPU and 0 otherwise |
| `+3` | Team member count |
| `+4 + member` | Source byte originally at `+0x564` |
| `+8 + member` | Source byte originally at `+0x568` |
| `+11 + member` | Character choice |
| `+14 + member` | CPU sentinel 99; normal human slot; tag type minus 3 |
| `+17 + member` | Original source-slot index |
| `+20 + member` | Original team-choice byte |

All other frontend bytes remain as they were. The standalone builder preserves
the original write order even for rejected configurations containing four
members on one team, where array fields overlap. The Start routine checks
readiness before calling it. Restore copies the twelve snapshot bytes back
to their four original slot positions; it does not undo the rest of packing.

### Cursor and mode title

The original control grid at `0x800f2368` contains control IDs, not character
IDs. Its 22 valid cells are:

```text
 1  --  --  14
 2   6  10  15
 3   7  11  16
 4   8  12  17
 5   9  13  18
19  20  21  22
```

Movement requires controller connection status exactly 1. The routine queries
Left, Right, Down, Up with short circuiting, requests sound 5 for movement,
then applies Left before Right before Up before Down. Thus Up wins simultaneous
Up/Down despite Down being queried earlier. Both axes wrap and skip the two
holes in the top row. Selection of the resulting widget, player cursor-marker
placement and the widgets' input handlers remain pending.

For mode 0/1, the title helper ignores OFF slots and switches to mode 1 with
suffix 119 (TEAM) when a team has multiple active slots. Otherwise it uses
mode 0 with suffix 174 (MELEE). Mode 2 and other bytes preserve both fields.

### Start/back and modal handling

The top-level process writes frontend `+0x258 = 1`, calls the linked-control
walker and `0x8001facc`, then visits pads 0..3. B requests sound 1, disables
selection input and returns mode menu destination 4. Start on a CPU/OFF slot
sets reason 1; other types call readiness. Rejections request sound 1 and
continue through the remaining pads in that same call. A later pad can replace
the reason, return back, or accept a match.

Acceptance requests sound 19, executes the complete packing routine, disables
selection input and returns 12 when frontend `+0x5d0` is nonzero, otherwise
16. Those destination screens and match loading are not implemented.

With a popup already present, selection input is disabled and A is queried on
pads 0..3 until one is pressed. A requests sound 19, clears the popup and
reenables selection input. The routine stays at destination 11. It does not
query B/Start or write `+0x258` on this path. Unlike the settings menus, this
top-level function has no explicit fade getter.

The linked-control walker and `0x8001facc` are explicit boundaries in the PC
development API and the oracle. The supplied update result is 4 or 11; the
real function's widget mutations are not substituted with invented behavior.
Input queries, sound requests and selection-input enable/disable requests are
recorded effects, with no hardware controller access or sound playback yet.

## Verification and development command

`tools/verify_quick_match.py` compares all modeled values, complete frontend
bytes and ordered effects against original instruction execution. Object/global
canaries and unmodeled object bytes are checked. It exhausts normal
HUMAN/CPU/OFF layouts and tag CPU/controller assignments, checks packing and
restoring sparse/full teams, traverses all cursor cells with every directional
mask, tests every seven-key mask on every pad, and exercises both destinations,
multiple Start requests, popups, unusual byte values and stateful sequences.
Malformed host requests are rejected with the entire input echoed and no effects.

The passing run compares 98,210 calls: 60,180 readiness, 4,669 packing, 4,669
restore, 2,102 cursor, 21,764 title and 4,826 top-level process calls. It checks
40,849 ordered boundary effects, 1,024 stateful steps and thirteen malformed
requests. All readiness reasons and destinations 4/11/12/16 are exercised.
Original construction/init is also executed for all sixteen connection masks.
The full existing RNG, event, asset, texture, font, frontend, navigation, mode,
Options, Fight Settings and Audio suites pass for the same executable.

The runner validates `build/pc/quick-match-verification.json`, including original
DOL, native executable, source and initialization texture hashes. This does not
establish matching compiler output, full selection-screen behavior or gameplay.

```powershell
& .\build\pc\wotw_core.exe --quick-match-demo
```

This CLI demonstration submits character IDs 0/1 as one human and one CPU,
leaves two slots OFF, checks readiness, packs the native configuration and
restores the choices. It prints the accepted destination and character records;
it does not start a match or change the interactive menu preview.

The original `0x8001facc` update chain now has a separate native implementation
covering pad disconnects, grid-to-widget selection, cursor markers and readiness
highlighting. The integrated Start process uses that real update body, retaining
the legacy dispatcher boundary in the selection API. See
[QUICK_SELECTION.md](QUICK_SELECTION.md). A further native continuation executes
mode/type/team/value handlers, image refresh and the dispatcher; see
[QUICK_WIDGETS.md](QUICK_WIDGETS.md). The six-routine API above retains its
original update boundary for standalone comparisons. Character/costume handlers
are now recovered in [QUICK_CHARACTERS.md](QUICK_CHARACTERS.md). Linked animation,
later costume updates, original entry and complete rendering remain next targets.
