# Quick selection widget input

`port/quick_widgets.cpp` extends [QUICK_SELECTION.md](QUICK_SELECTION.md) with
native mode, player-type and team changes, the frontend byte `+0x564`, team
image refresh and the widget dispatcher. The native update/process sequence
can now execute these real handlers. Character cycling, the bottom widgets and
the linked-control animation walker remain explicit boundaries. Complete
selection rendering, original entry behavior, match loading and gameplay are
still unfinished.
The next continuation now recovers character and costume input/cycling/reset,
integrated into an extended native widget API. See
[QUICK_CHARACTERS.md](QUICK_CHARACTERS.md); the legacy API described below
retains its earlier boundaries for standalone comparison.

## Original routines

| Original entry | Native function |
| --- | --- |
| `0x80020bb4` | `change_quick_mode` |
| `0x80021178` | `change_quick_player_type` |
| `0x80021604` | `change_quick_team` |
| `0x80021850` | `change_quick_field_564` |
| `0x8001fc80` | `refresh_quick_team_images` |
| `0x80020978` | `process_quick_widget` |

The `--serve-quick-widgets` development API adds these six operations plus
integrated update and process to the native executable. It extends the legacy
selection record with four team-image records, totaling 4488 state bytes.
The older match and selection APIs retain their original layouts and boundaries.
This API does not open an interactive Quick Game screen.

## Input dispatch and slot targeting

The dispatcher tests key IDs 7 and 8 with short circuiting. It examines the
requested player's stored current control, without adding an enabled/visible
or connected-pad check. Mode, type and team handlers request sound 19 through
the dispatcher. Back requests sound 1 and returns destination 4; the other
paths return 11. Unrelated controls and null selection preserve the state.

Each value handler repeats its own key queries. Key 7 takes priority when both
are pressed. Changes target `columns[player]`, which can identify another
player's slot, rather than the slot inferred from the selected widget pointer.
The verifier deliberately separates those two values. Physical controller
button names and the PC key mapping for IDs 7/8 remain unconfirmed.

## Mode, player type and teams

Mode changes cycle 0/1/2. Mode 0 initializes distinct teams 0,1,2,3; modes 1/2
initialize teams 0,0,1,1. In modes 0/1, a nonzero connection status becomes
HUMAN type 0; in mode 2 it becomes that slot's tag owner type 3..6. Zero
connection status becomes CPU type 1. All type/team suffixes and the mode
suffix are refreshed, followed by all four team images. Mode suffixes are
174 (MELEE), 119 (TEAM), and 35 (TAG TEAM). The separate automatic title helper
still runs at the end of a complete control update.

Normal player types cycle HUMAN, CPU and OFF. The original conditionally skips
HUMAN for a disconnected target slot; connection status is tested for zero,
which differs from the cursor's requirement for status exactly 1. Tag mode
scans byte values until an allowed owner/CPU value is reached and can skip the
target slot's owner when it is disconnected. It preserves signed-byte tests
and byte wraparound, including unusual enum values supplied for verification.
The resulting valid type receives suffix 180,118,185,181,182,183 or 184.

Team changes wrap through 0..3 in normal modes and 0..1 in tag mode. Suffixes
190..193 identify team choices. The handler refreshes all team images after a
value-change request, even when an unknown mode leaves the team byte unchanged.

The intermediate handler changes the frontend byte at `+0x564 + column*0x17`.
Increment is allowed for values 0..4; decrement is allowed for any nonzero
byte. Sound 4 is requested only when the byte changes. Values above 5 are
preserved by increment and decremented normally. Its gameplay meaning remains
unnamed until the render and gameplay consumers establish it.

## Team images

Team 0/1/2/3 binds MPUR/MRED/MYEL/MGRE from `GFX/FE/FE.gmf`. The original asset
reader confirms that each texture is 128x256. Image initialization computes
normalized width/height from those dimensions, existing scale factors and the
640x480 reference viewport, then computes half sizes. The native code preserves
single-precision multiplication/division ordering. Scale factors and render
coordinates remain as supplied.

The native image record uses a portable frontend-file identity and texture
index rather than GameCube pointers. The oracle maps them to its real reference
addresses and shader IDs. Common-record fields at the same offsets as image
width and half-height remain synchronized for complete state comparison; they
are not interpreted as image alignment or suffix semantics.

Texture lookup, dimensions and reference viewport queries are recorded in
order as effects 15..18. These are CPU image updates, not a claim that the
complete selection renderer has been reconstructed or that Aurora is integrated.

## Verification and remaining boundaries

`tools/verify_quick_widgets.py` executes the original mode/type/team/value
handlers, dispatcher, team-image refresh, image initializer and size calculation.
It compares complete modeled state, all frontend bytes, ordered effects and
unexpected writes across the full 0x6458-byte object and global guards. It
extracts initial state and texture metadata from original constructor/reader
execution. Build, source, executable and texture hashes gate the passing report
at `build/pc/quick-widget-verification.json` and the full research runner.

Coverage includes every actor and target column, normal type values across
mode/key/connection combinations, all unusual type and mode bytes, every byte
for the `+0x564` value, all team-image combinations with randomized float scales,
all 51 controls and null selection, and stateful integrated updates with
independent four-pad input, shared selections, popups and Start/tournament paths.
Malformed requests must echo the full input atomically with no effects.

The focused run passes 28,096 comparisons: 1,024 mode, 7,232 type, 1,280 team,
16,384 intermediate-value, 256 image refresh, 832 dispatcher, 342 update and
746 process calls. It compares 262,765 ordered effects and includes 1,024
stateful steps and twelve malformed requests rejected atomically.
The full research runner also passes the existing RNG, events, asset paths,
textures, fonts, frontend, navigation, mode, Options, Fight Settings, Audio,
Quick match and legacy selection suites for this same executable. The combined
report is `build/research/summary.json`; the run log is
`build/research/widget-continuation-run.log` (2026-10-11). Source, executable
and asset hashes were validated before the combined report was marked passed.

Character handler `0x8002103c` and bottom handler `0x8002195c` are explicit
boundaries, recorded as effect 14 with kind 0/1. Their caller's dispatch logic
executes, but these two handlers supply no invented mutations. The original
linked-control animation walker remains a boundary in top-level process.
Sound requests are recorded; sound playback and hardware polling are pending.

Next targets are character cycling at `0x8001288c` / `0x80012988`, bottom-widget
cycling at `0x80012240` / `0x800122cc`, their animation/reset calls, original
entry behavior and complete selection rendering. The interactive preview still
contains the existing mode, Options, Fight Settings and Audio screens.

## Next handler dependencies identified

Static inspection of the original cycling callees identifies two runtime
tables in BSS: eleven availability words at `0x801a5b8c`, and six-byte costume
records at `0x801a5b48`. Neither table is stored in the DOL; their initialized
values must come from the original save/default setup. The costume table's
meaning is supported by `SAVE_IsCostumeUnlocked__FUcUc` at `0x80029a24`, which
searches a character's first five bytes using the count in its sixth byte.

The bottom control stores its slot, cached character and selected costume index
at `+0x738/+0x739/+0x73a`, with an update flag at `+0x73c`. The decrement/increment
callees cycle that index and request sound 0; `0x80012358` copies the selected
costume ID into frontend `+0x568 + slot*0x17`. The outer bottom handler rejects
characters with at most one unlocked costume and requests sound 1 instead.
These observations do not yet implement or verify the bottom handler natively.

Constructor/init execution confirms bottom-control vtable `0x80190ab0` and its
reset entry `0x80011dd4`, with zero this-pointer adjustment. The character
handler resets the bottom control before cycling the portrait/character ID,
so both widgets' state must be recovered together. The character loop also
checks frontend `+0x5be` and the first slot's choice when deciding which IDs
to skip. Preserve those conditions during differential verification rather
than assuming every unlocked character can always be selected.
