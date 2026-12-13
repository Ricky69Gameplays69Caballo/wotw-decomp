# Original frontend rendering and control navigation on PC

The native Windows executable loads the game's six-language text table and
reconstructs the FE_CLabel text and selection-panel paths. Its mode-menu preview uses the
original initialized positions, height, alignment, and selection scale for
CHALLENGE, Quick Game, Tournament, and OPTIONS. It renders these labels over
the already verified BG1 texture with the original FONT atlas, textured
selection panel, and localized controller-button footer.

This is a frontend rendering preview. Mode entry, controller-dependent availability,
activation and returned destination IDs are reconstructed and verified separately.
The Options root, Fight Settings and Audio are now implemented; other settings and mode
destinations and matches remain unfinished. Up/Down drives the recovered
mode input and linked-control navigation through a PC keyboard adapter. L and H are
inspection controls. Hardware controller polling and the complete menu state
machine remain unfinished.

## Run

```powershell
& .\tools\run_research.ps1
& .\tools\run_pc_preview.ps1 -View MenuText
```

Up/Down changes the selected label, L cycles the six languages, H switches
between HILI and HIL2 selection panels, and Esc closes
the window. Enter opens OPTIONS; B/Backspace or selecting EXIT returns to the
mode menu. FIGHT SETTINGS and AUDIO open with Enter, Left/Right changes values, CONFIRM
applies them for this session, and B cancels. Other destinations remain pending. Selection grows by the original approximately 0.02 scale step per
render call, up to approximately 1.15; deselection shrinks toward 1.0. Entry and
mode-menu language changes reset scale to 1 and apply the original Spanish height of
0.0493, or 0.058 for other languages. The PC
timer requests a render every 16 ms. Original frame timing is not established
by this preview. Close the viewer before rebuilding its executable.

```powershell
& .\build\pc\wotw_core.exe --frontend-info .\game\assets\files
& .\build\pc\wotw_core.exe --get-game-text .\game\assets\files 0 220
& .\build\pc\wotw_core.exe --export-menu-text .\game\assets\files .\build\pc\menu-text-preview.png
& .\build\pc\wotw_core.exe --export-menu-frame .\game\assets\files 1 15 5 .\build\pc\menu-frame.png
```

The frame export takes language, render count (1..120), and selection (0..7).
Selections 0..3 choose the four labels with HILI; 4..7 choose them with HIL2.
The example exports French after 15 calls, selecting Quick Game with HIL2.

Text lookup returns the table offset and hex-encoded single-byte text, preserving
accents and embedded font controls. Language indices are English, French,
German, Spanish, Italian, and Dutch. Lookup IDs range from 0 to 273. Original
invalid language bytes 6..255 return English record 36 (blank), independently
of the requested ID. The native API additionally rejects out-of-range IDs.
The runtime uses extracted assets and never executes PowerPC instructions.

## Original instruction evidence

`tools/trace_frontend.py` extends the original font CPU trace. The label and mode
constructors, mode initialization, localization functions, C library string
operations, selection-scale instructions, formatted text wrapper, and glyph
layout, panel sizing, shared panel animation, alpha pulsing, and footer-pair
rendering execute from the verified GTJE5L DOL. Graphics submission remains a
captured boundary rather than an original GPU implementation.

| Address | Role |
| --- | --- |
| `0x8010d139` | Six tables, each with 274 fixed 255-byte records |
| `0x8010d138`, `0x801a5c04` | Current and saved language bytes |
| `0x8000ffd4` | TXT_GetString |
| `0x80010040`, `0x80010054`, `0x8001006c`, `0x80010078` | Change, validate, read, and reset language |
| `0x80010784` | FE_CLabel constructor |
| `0x8001085c` | FE_CLabel render |
| `0x80016ba8`, `0x80016de8` | Mode-menu constructor and initialization |
| `0x800f1330`, `0x800f1334`, `0x800f134c` | Float scale step, maximum, and minimum |
| `0x800f1310` | Override color `[128,128,128,64]` |
| `0x8000be78` | Selected multiline width helper, with a 128-byte stack buffer |
| `0x80010684`, `0x80010700`, `0x80010740` | Temporary bitmap construction, texture setup, and render |
| `0x80010108`, `0x80010254` | Sprite quad submission and dimension conversion |
| `0x801736d0`, `0x801736d4`, `0x801736d8` | Panel update gate, direction, and byte counter |
| `0x801736d9`, `0x801736da` | Shared alpha and byte delta |
| `0x800113e4`, `0x80011464` | Footer-pair initialization and render |

The original mode object initializes seven button records:

| Record | String ID | English text | x | y |
| ---: | ---: | --- | ---: | ---: |
| 0 | 29 | CHALLENGE | 0.5 | 0.25 |
| 1 | 220 | Quick Game | 0.5 | 0.4 |
| 2 | 221 | Tournament | 0.5 | 0.55 |
| 3 | 32 | VERSUS | 0.5 | 0.7 |
| 4 | 34 | TAG VERSUS | 0.5 | 0.8 |
| 5 | 35 | TAG TEAM | 0.5 | 0.9 |
| 6 | 30 | OPTIONS | 0.5 | 0.7 |

All use the original float height `0.057999998331069946`, initial scale 1,
horizontal-centering flag 1, and label color `[128,128,128,128]`. Following the
original control links at object `+0x10` and node `+0x68` proves the initial chain
is records 0, 1, 2, 6, then the footer pair. Other initialized buttons are
disconnected until controller-dependent activation. The trace asserts this
chain and checks constructor guard bytes.

The portable text path preserves visibility, selected/deselected animation,
disabled animation, both font definitions, suffix concatenation, color
override, and alignment. Invisible labels emit no quads and retain their scale.
Every actual text record is NUL terminated, at most 215 bytes, and contains no
printf directives; the native path passes literal text to the existing
post-printf layout API. General variadic formatting is not implemented here.
Font sprite state currently resets between native label calls; general
persistence needs the broader frontend object integration. The verified mode
sequence is unaffected: its menu labels contain no icons, and its footer
explicitly sizes BUTX on every render.

The selected bitmap uses HILI or HIL2, each 128 by 32 pixels, drawn before text.
It measures text at nominal label height, converts width/height to sprite scale,
caps horizontal scale at the original 3.45, and applies the shared pulse. The
counter expands over 15 calls, then contracts from 25 to zero; byte wraparound
and the update gate are preserved. Multiline panels use the widest line and
the original 0.9 padding factor. Their width helper also tests the first byte
of the entire string when deciding whether to double an icon's width.

The separate label pulse flag updates the shared alpha with byte addition,
clamps it to 32..127, and reverses its byte delta. Initial delta 255 gives way
to 2 or 254 at the bounds. The resulting alpha affects the base text and icons;
an explicit font highlight control retains its own color. The default mode
labels have this alpha flag disabled, while the selected panel animates.

The footer pair renders its two embedded labels in order. Initialization gives
them string IDs 36 (blank) and 75 (`8, 'X'` followed by SELECT), height about 0.03,
left/right alignment, and `[128,128,127,127]` color. The uppercase icon control
uses the original GameCube A-button artwork in the BUTX texture. Both localized
footer records are extracted from the initialized mode object.

Fifty-four localized multiline records are at least 128 bytes. Assigning
selection to them would overflow the original width helper's stack buffer.
Verification renders these records as unselected labels; it does not claim
original equivalence for that unsafe selected configuration. The native path
uses bounded vectors instead of reproducing the stack overwrite. The full
panel API rejects selected multiline text at least 128 bytes long. It also
rejects selected multiline high-bit characters: the original helper sign-extends
those bytes into a lookup before its table, reading pointer-bearing memory.
ASCII multiline panels below 128 bytes and localized single-line menu panels
are verified. Unselected localized dialogs remain supported by the text path.

## Extracted data and checks

Ignored `game/assets/files/GFX/FE/frontend_text.bin` is 419,540 bytes:

| Offset | WFT2 payload |
| ---: | --- |
| 0 | 20-byte big-endian header: magic, length, language count, record count, record size |
| 20 | 12 bytes of animation float bits |
| 32 | 16 bytes of override color words |
| 48 | Seven 20-byte records: ID, flags, x, y, height, scale |
| 188 | Eight original decoration float words |
| 220 | 12-byte shared animation state |
| 232 | Two width/height pairs for selection textures |
| 240 | Two 40-byte initialized footer-label specifications |
| 320 | 419,220 bytes of original localized records |

The 12-byte animation record is an update-gate word, direction float bits,
counter byte, alpha byte, delta byte, and alternate-panel byte. The 40-byte label
record is ID (16 bits), suffix byte, font-style byte, flags (16 bits), state
(16 bits: visible, selected, animated, override color, pulse), four float words
(x, y, height, scale), and four color words. `--render-label ROOT LANGUAGE
LABEL_HEX ANIMATION_HEX` accepts these records and returns ordered quads plus
the updated scale and shared state. `--layout-label` retains its text-only API.

The reader checks exact length, header counts, finite/bounded animation and
label parameters, valid IDs, and every record's NUL termination. Game data stays
outside source control.

`tools/verify_frontend.py` writes `build/pc/frontend-verification.json` and checks:

- 1,644 actual string records and 2,394 original/native lookups, including all
  invalid language bytes and the original saved-language state.
- 2,080 label cases with 38,204 quads, comparing atlas rectangles, colors,
  interface flags, exact coordinate bits, and the mutated scale bits.
- All actual strings, seven initialized mode records, 160 varied label cases,
  and 24 consecutive growth/shrink calls, including reversal and clamping.
- 987 full render cases compare 15,453 ordered quads, including 593 panels,
  exact float bits, and all updated shared animation bytes. They cover both
  panel textures, all six languages, safe original
  multiline records, all 256 alpha-byte values, paused updates, byte wraparound,
  direction reversals, and 120 consecutive stateful calls.
- Twenty-seven malformed data, CLI, label/animation, and unsupported original configurations
  fail explicitly.
- Six complete menu-label/footer composites (1,843,200 pixels), covering all
  languages and both panel textures at different animation frames, against an
  independent raster adapter fed by original ordered draws.
- A visible Win32 client capture, Down/L dispatch, and resulting selection and
  language state.

The preview uses the PC nearest-neighbor sampling policy documented in
[FONTS.md](FONTS.md), so this is not original GPU or full-frame verification.
The report records executable, DOL, source, extracted-data, and composite-frame hashes.
`research_status.py` rejects stale reports, and `run_research.ps1` includes this
suite after the font suite. Frontend counts remain separate from the 17 fully
reconstructed isolated routines.

## Recovered linked-control navigation

`port/menu_navigation.cpp` reconstructs six FE_CMenu routines:

| Routine | Original address |
| --- | --- |
| Constructor/reset of menu links and cursors | `0x80013f80` |
| Append a control, establishing next/previous links | `0x80014024` |
| Explicit selection | `0x8001432c` |
| Move forward | `0x80014064` |
| Move backward | `0x800141c8` |
| Get a player's selected control | `0x800143a8` |

The object holds four selected-control pointers, list head/tail, and a
per-player policy word. Each control's visible, enabled, selected, and blocked
words are at `+0x44`, `+0x48`, `+0x4c`, and `+0x50`; its next/previous links are
at `+0x68`/`+0x6c`. The native research API uses indices into eight controls
instead of guest pointers. The host pool now holds ten controls to include the
Options object's unlinked Video/Languages buttons. The older research protocol
retains its eight-control layout; the Options protocol serializes ten.

Forward/backward movement skips disabled or blocked controls, wraps at the
list ends, and ignores visibility. If no other control qualifies, it preserves
the current cursor and flags. Explicit selection only checks enabled; the target
can be an owned control outside the list. The original mode constructor selects
its first button before any controls are appended. With
the per-player policy disabled, selection clears the entire chain and uses
cursor zero. With it enabled, only the requested cursor's old control is
cleared; cursors share control flags, so one cursor can clear a flag still
referenced by another. The getter always returns the requested slot. Reset
clears menu state while leaving separately owned control fields unchanged.

The original requests frontend sound 5 before every movement, including
movement that finds no eligible control. Verification captures that submission
boundary; sound playback is not implemented in the PC preview.

`tools/verify_menu_navigation.py` executes the original instructions and compares
all cursors, links, and control fields with the native executable. It checks
23,240 calls across all six routines, all 510 eligibility masks for chain lengths
one through eight, 4,096 stateful steps, and 16,388 sound requests. It also checks
unmodeled original object bytes and rejects 13 malformed native graphs/operations.
Cases include empty lists, selection of unlinked controls, and the original
select-before-append construction sequence. Movement requires a linked current
control in the native API, avoiding the original's invalid-pointer behavior.
Its report is `build/pc/menu-navigation-verification.json`, with executable,
source, DOL, and comparison hashes. The runner and summary validate this report.
These native/original comparisons are separate from the 17 routines also tested
as rebuilt PowerPC candidates.

The preview now appends controls 0, 1, 2, 6 and the disabled footer 7 into
this control list. Up/Down uses the recovered mode input and movement routines; frame exports
use the recovered explicit selection routine. Original initialization checks
confirm the graph, cursor policy, and visible/enabled/selected/blocked flags.
The rendering and visible Down/L input checks continue to cover this integration.

Next work can recover hardware controller polling and destination menu states,
then integrate general persistent font
state. Geometry, gameplay, and audio remain necessary for a playable match.

## Recovered mode entry and activation

`port/mode_menu.cpp` reconstructs mode entry at `0x80016c48` and the
render/input/state-return routine at `0x80016ffc..0x80017674`.
`0x800066c8` reads a pad object's
connected word at `+0xd0`; `0x800068b8` reads its 16-bit activity field at `+0xcc`.
Both obtain the pad from the array referenced by the input manager's first word.
`0x8000650c` delegates input IDs through the pad vtable at `+0xe4`, slot `+0x40`.
The mode calls input ID 6 for forward navigation, 5 for backward navigation,
and 1 for activation. Its menu vtable `0x80190ce0` resolves the navigation slots
to the reconstructed `0x80014064` and `0x800141c8` routines.

The entry path resets the inactivity counter, checks team-mode permission and
the first two pad connection words, and moves either of the first two cursors
away from TAG TEAM before disabling it when two pads are unavailable. Process
also checks availability after its render boundary; in the single-pad branch
it leaves TAG VERSUS flags untouched. Fade state at frontend `+0x5c` suppresses
input after rendering and availability updates.

Entry also resets every mode label's scale to 1 while
setting nominal height to about 0.0493 for Spanish and 0.058 for other languages.
The interactive preview applies this entry behavior on startup and language
changes. Static frame exports preserve constructor/init state so existing
original-render comparisons retain their exact reference. Up/Down passes input
IDs 5/6 through the recovered mode process routine with a single keyboard pad;
hardware pad polling, real clock progression and audio playback remain pending.

Activation branches return destination IDs 10 (CHALLENGE), 11 (Quick Game and
Tournament), 6 (OPTIONS), 14 (VERSUS), 5 (TAG VERSUS), and 15 (TAG TEAM), with
additional frontend/game-global configuration writes:

| Selection | Destination ID | Verified configuration |
| --- | ---: | --- |
| CHALLENGE | 10 | Single challenge defaults; global mode byte 3 |
| Quick Game | 11 | Quick-game word cleared; mode byte 4 |
| Tournament | 11 | Tournament word and global tournament flag set; mode byte 4 |
| OPTIONS | 6 | No additional activation settings |
| VERSUS | 14 | Two player defaults; match values 99 |
| TAG VERSUS | 5 | Team defaults and associated player flags |
| TAG TEAM | 15 | Team defaults with its distinct player flags |

Quick Game preserves an existing global tournament flag. All activating pads
compare cursor zero even under the per-player cursor policy. Direction queries
precede activation, and selection sound 19 is requested before comparing the
selected control. An unrecognized control stays in mode 4 and continues polling.
These quirks are preserved rather than replaced with expected menu behavior.

The process sets frontend words `+0x258` and `+0x5dc` to 1. Activity resets the
clock before each player's elapsed query. Inactivity returns 22 and writes mode
byte 5 only when the counter equals `30 * framesPerSecond` exactly, including
32-bit wraparound. The counter is at `0x801740e0`; the FPS word is at
`0x800fc960` (signed displacement `-0x36a0` from `0x80100000`).

`tools/verify_mode_menu.py` compares 2,116 entry and 1,714 process calls, including
512 stateful steps, all connection masks, language bytes, team-permission branches,
every activating pad, combined direction/select queries, fade suppression and
timeout boundaries. It compares full 0x600-byte frontend settings, game-global
fields, cursor/control/label state and 25,336 ordered boundary effects; it checks
unmodeled original object/global bytes and canaries, and rejects six malformed
requests. Original connection, activity, clock reset/getter and configuration
setter instructions execute in the trace. Rendering, key polling and sound are
captured at their platform boundaries. Rendering has its separate verifier.

The report is `build/pc/mode-menu-verification.json`; the runner and research
summary validate its source, executable and DOL hashes. Destination IDs are
implemented as outputs of the development API, while their screens, transitions
and matches remain unfinished. The preview now activates Options, Fight Settings and Audio;
its instant PC switch does not reproduce the original fade transition.

### Destination tracing starting points

Static DOL inspection establishes the next dispatch boundaries. The frontend
stores menu objects in the array beginning at object `+4`, indexed by destination
ID. Process at `0x800150e4..0x80015108` calls the active object's vtable pair
`+0x28/+0x2c`. A changed destination is stored at frontend `+0x64`; transition
completion calls the destination's entry pair `+0x30/+0x34` at
`0x80015010..0x80015028`. These dispatch/transition paths are not yet ported.

| Destination | Frontend pointer field | Construction evidence | Vtable | Init / entry / process |
| --- | --- | --- | --- | --- |
| OPTIONS (6) | `+0x1c` | `0x6b8` allocation at `0x80014928`; inline construction to `0x80014994` | `0x80191158` | `0x80021a6c` / `0x80014460` / `0x80021e58` |
| Quick Game / Tournament (11) | `+0x30` | `0x6458` allocation at `0x80014ab0`; constructor `0x800e2fa0` | `0x80190fb8` | `0x8001dc60` / `0x8001d9c4` / `0x8001ea6c` |

The Options root now has the dynamic checks described below. Quick
Game/Tournament construction and initialization are traced, and six setup
routines have native reconstructions: readiness, packing/restore, grid cursor,
mode title and Start/back/modal handling. Their full widget-update chain and
selection-screen rendering are pending; see [QUICK_MATCH.md](QUICK_MATCH.md).
The OPTIONS object owns a title, eight button records and a footer pair; its
initialization appends eight controls at `0x80021d10..0x80021df0`. Its entry
uses the generic linked-control callback walker at `0x80014460`.
Destination 11 additionally calls input-manager routine `0x8000668c` with
argument 1 and resets the clock at `0x800151d0..0x800151e4` before the
transition. Trace these dependencies before enabling preview activation.

## Options root screen on PC

`tools/trace_options.py` executes the original menu/control constructors and
Options initialization at `0x80021a6c`, followed by entry at `0x80014460`.
Entry's callbacks leave these controls unchanged, so reentry preserves their
selection and animation scales. The extracted `GFX/FE/options_menu.bin` stays
in ignored game data. Its WOP2 format contains a 20-byte header, a 268-byte
ten-control graph, and eleven 40-byte label records (728 bytes total).
There are nine owned title/button records and two footer label records.

The actual eight-control render/navigation chain is title, footer pair, Fight
Settings, Save Game, Audio, Credits, Cheats Menu, EXIT. Video and Languages
are initialized owned buttons outside this chain and remain outside the PC
screen. The original chooses Fight Settings, with shared cursor policy zero.
The native loader checks dimensions, record fields and a bounded acyclic graph.

`port/options_menu.cpp` reconstructs process at `0x80021e58..0x80022034`.
It sets frontend `+0x258` to 1, then suppresses input while fade word `+0x5c`
is nonzero. Each pad queries forward (6), backward (5), Back (2), and Select
(1), in that order. Movement requests sound 5. Back requests sound 1 and
returns mode 4 before querying Select. Select requests sound 19; all pads
compare cursor zero. Selecting EXIT returns mode 4 without an additional
Back sound. The process itself does not render or query the inactivity clock.

| Owned button | Destination ID | Present in the GameCube Options chain |
| --- | ---: | --- |
| Fight Settings | 7 | Yes |
| Save Game | 18 | Yes |
| Audio | 8 | Yes |
| Credits | 21 | Yes |
| Cheats Menu | 19 | Yes |
| EXIT | 4 | Yes |
| Video | 9 | No |
| Languages | 0 | No |

The UI renders the original linked-control order, including the button draw
wrapper and both localized B/A footer prompts. It opens Options through the
recovered mode activation result, and returns through recovered Options Back
or EXIT results. Shared frontend settings and the Options selection survive
these switches. Mode reentry uses the recovered mode entry routine. Settings
children remain verified destination outputs; Fight Settings and Audio now have their own
screens and entry/process checks below.
The PC switch is immediate; original frontend fade/dispatch timing is pending.

This screen exposed a font dependency: drawing B advances using the current
size of the A sprite. The original retains six icon sizes separately for each
font style between draw calls and frames. `FontDrawState` now carries those
sizes through the menu renderer, including mode/Options switches. Isolated
font/label CLI calls retain their fresh-state behavior. Other general font
state remains outside the established scope.

`tools/verify_options_menu.py` checks 3,312 process calls, including 1,024
stateful steps, ten owned cursor targets, combined direction/Back/Select input,
all activating pads, both cursor policies and fade suppression. It compares
all frontend bytes, cursor/control state, 34,321 ordered key/sound effects,
and unmodeled original object/global bytes with canaries. It rejects six
malformed graphs and seven malformed extracted data files.

Rendering checks compare 36 complete control-chain cases across all six
languages, both highlight textures and animation runs up to 80 frames, with
3,168 ordered quads and exact float/color/state bits. Six composites compare
1,843,200 pixels against original draws under the established PC raster policy.
A visible Windows capture checks Mode/Options entry, Back, reentry, selection,
language change and preserved cursor state through six key dispatches.
`run_research.ps1` includes this suite; the summary validates the report at
`build/pc/options-menu-verification.json` and its source, DOL, executable and
extracted data hashes. These counts remain separate from the isolated routines.

```powershell
& .\build\pc\wotw_core.exe --options-info .\game\assets\files
& .\build\pc\wotw_core.exe --export-options-frame .\game\assets\files 0 1 1 .\build\pc\options.png
```

## Fight Settings entry, input and rendering

`tools/trace_fight_settings.py` executes the original base-menu, label, six
button and footer constructors for the 0x598-byte object. It uses vtable
`0x801910f0`, initialization `0x8002229c`, entry `0x80022034..0x8002229c`,
process `0x8002260c..0x80022b34`, and inherited render `0x800143b4`.
Frontend stores this destination-7 object at `+0x20`.
The linked order is title, footer, time, rounds, difficulty, rumble, player
markers, CONFIRM. The title/footer are disabled. The five selector bytes live
at each button's `+0x8c`; the suffix byte is the label's `+0x8a`.
The ignored WFS2 file `GFX/FE/fight_settings.bin` contains a 20-byte header,
a 268-byte graph (eight owned nodes, two unused slots), and nine 40-byte labels,
648 bytes total. The loader validates the graph, cursor range and label fields.

| Setting | Original address | Entry values / selector |
| --- | --- | --- |
| Time | `0x801a5c10` word | 60/90/120/-1 -> 0/1/2/3 |
| Rounds | `0x801a5c14` byte | 1/3/5 -> 0/1/2 |
| Difficulty | `0x801a5c15` byte | 0/1/2 -> 0/1/2 |
| Rumble | `0x801a5bf8` word | zero/nonzero -> 0/1 |
| Player markers | `0x801a5c00` word | zero/nonzero -> 0/1 |

Entry applies height 0.03 for Spanish and 0.04 otherwise to the five setting
rows, including the shared height word at `0x80173da8`. It preserves their
scales, current cursor and selection. Invalid time normalizes to 90 and writes
the global time value. Invalid rounds/difficulty preserve the old selector
and suffix; rumble and markers interpret any nonzero word as on.

Process writes frontend `+0x258 = 1`, suppresses input when fade `+0x5c` is
nonzero, then visits pads 0..3. It queries Down (6), Up (5), B (2), A (1),
Right (4) if A was false, Left (3), then A (1) again. Direction movement uses
the recovered graph helpers and requests sound 5. B requests sound 1 and
returns Options (6) immediately, without applying any draft values or
refreshing suffixes. A/Right increments, Left decrements and wins simultaneous
input, and either requests sound 19 even on non-setting controls. Values
wrap; the two booleans toggle. All pads change the control at cursor zero.
CONFIRM+A applies all five draft choices and returns Options before updating
suffixes. Otherwise, after all pads, the five suffixes refresh from selectors.
Sound calls are compared at the boundary; audio playback remains pending.

The PC uses a session `FightSettings` configuration rather than console memory
addresses. The initial 90/3/medium/on/on configuration is a test fixture;
original boot/default-loading and saves remain unfinished. Rumble is a stored
choice with no hardware output yet. The mode/Options/Fight screen switches are
immediate and preserve their own cursor/animation values. L is an inspection
key which reruns entry and restores the applied settings for the new language.

`tools/verify_fight_settings.py` checks 1,096 entry and 9,218 process calls,
including every six-key mask for each pad, each owned selection and both cursor
policies, every possible selector byte under A/Left/Right, malformed saved
values, fade suppression, 256 varied confirm states and 1,024 stateful steps.
It compares all frontend bytes, graph/selection fields, heights, suffixes,
selectors and setting values, and 226,989 ordered input/sound effects. It also
checks canaries and all unmodeled original object/global/configuration bytes.
Seven malformed protocol requests and seven malformed assets are rejected.

Rendering compares 36 six-language cases across all six selectable rows, both
highlight textures and up to 80 frames: 4,158 ordered quads, scale bits and
shared animation bytes. Six composites compare 1,843,200 pixels against
original draw requests under the PC raster policy. The 22-key visible Win32
check changes every setting, confirms, reenters, changes time, cancels,
reenters and inspects another language; the applied values and draft suffixes
are checked at completion. The runner and summary validate the report
`build/pc/fight-settings-verification.json`, including source, DOL, executable
and extracted-data hashes.

```powershell
& .\build\pc\wotw_core.exe --fight-settings-info .\game\assets\files
& .\build\pc\wotw_core.exe --export-fight-settings-frame .\game\assets\files 0 1 1 .\build\pc\fight-settings.png
```

## Audio menu and sound-manager volume setter

`tools/trace_audio_menu.py` executes the original constructors for the 0x3e8-byte
Audio object stored at frontend `+0x24` (destination 8). Its vtable is
`0x80191088`; initialization is `0x80022bdc..0x80022e38`, entry is
`0x80022b34..0x80022bdc`, and process is `0x80022e38..0x80023314`.
Rendering uses the inherited linked-control walker at `0x800143b4`.
Title, footer, MUSIC, EFFECTS and CONFIRM form the chain. The title/footer are
disabled. Button selectors live at `+0x8c`, suffixes at `+0x8a`; the two footer
labels start at object `+0x2d0` and `+0x35c`. The ignored WAS2 asset
`GFX/FE/audio_menu.bin` contains a 20-byte header, 268-byte graph (five owned
nodes and five unused slots), six 40-byte labels, eleven suffix IDs and a zero
padding byte: 540 bytes total. The loader checks dimensions, graph/cursors,
label fields and padding; suffix IDs are original bytes from `0x80173dac`.

Entry reads music float `0x801a5c08` and effects float `0x801a5c0c`. Each
selector is obtained by one single-precision fused multiply-add `volume * 10 +
0.5`, then truncation toward zero. The UI displays steps 0..10 using localized
suffix IDs 95..105. Heights, scales, selection and cursor remain unchanged.
The native interface accepts saved volumes in [0,1]; nonfinite/out-of-range
configuration is rejected before the original-style suffix lookup could read
beyond its eleven-element table. This input validation is a PC boundary.

Process sets frontend `+0x258 = 1` and suppresses input when fade `+0x5c` is
nonzero. Each pad queries Down (6), Up (5), B (2), A (1), Right (4) only if A
was false, Left (3), then A (1) again. Movement requests sound 5. All pads
change the row at cursor zero. A/Right increments and wraps 10 to 0; Left
decrements and wraps 0 to 10. Each requests sound 19, including on non-volume
controls. If both directions are active, increment and decrement run separately
and each issues a volume-preview request. Only the changed row's suffix updates.

A volume change calls sound manager `0x8007ad0c` with effects in FPR1 and music
in FPR2, each selector divided by 10 using single-precision division. It updates
runtime gain state, while the saved configuration stays unchanged. B requests
sound 1, restores both saved gains through the same setter, and returns Options
immediately. CONFIRM+A saves both selector-derived floats, reapplies them to
the sound manager and returns Options. Reentry restores saved selectors/suffixes.

`apply_audio_volumes` reconstructs the setter at `0x8007ad0c..0x8007ada8`.
For each requested gain in [0,1], it updates the corresponding sound-object
float: music at `+0` then effects at `+4`. Music gain dispatch `0x800bfa78`
precedes effects dispatch `0x800bf40c`; invalid requests leave that channel
unchanged and do not dispatch it. The original setter instructions execute
in the verifier; only the downstream mixer calls are intercepted. Native
`ModeEffects` IDs 6/7/8 represent the pair request, music dispatch and effects
dispatch, with IEEE float bits preserved. No audio samples are decoded or played
by this implementation. Session configuration starts at a 0.8/0.8 fixture;
original boot/save loading remains pending.

`tools/verify_audio_menu.py` compares 850 entry calls, including both rows at
all step values, signed zero/subnormal values, floats around every rounding
threshold and random valid gains; 5,764 process calls cover all six-key masks
for all five owned selections, all pads and both cursor policies, every pair
of 0..10 selectors under A/B/Left/Right/simultaneous directions, fade suppression,
and 1,024 stateful steps. Another 121 calls compare the full sound-manager
setter with valid, negative, greater-than-one, infinite and NaN gains.
It compares complete object/frontend/configuration/runtime state and 148,551
ordered input/sound/volume/mixer boundaries, with canaries and checks for
unmodeled fields. Nine malformed state requests and eight malformed asset
files are rejected atomically.

Rendering checks all eleven volume suffixes in all six languages across the
three selectable controls, both highlight textures and animation through 80
frames: 66 cases and 3,400 ordered quads, with exact scale/animation bits.
Six composites compare 1,843,200 pixels under the established PC raster policy.
The 18-key visible Win32 test checks wrapping, CONFIRM, Options reentry,
draft changes, B restoring runtime gains, reentry and language inspection.
The runner and summary validate `build/pc/audio-menu-verification.json`, its
source/DOL/executable hashes and extracted data hash.

```powershell
& .\build\pc\wotw_core.exe --audio-info .\game\assets\files
& .\build\pc\wotw_core.exe --export-audio-frame .\game\assets\files 0 1 1 .\build\pc\audio.png
```

For render inspection, selection may be `SELECT,MUSIC_STEP,EFFECTS_STEP`;
selection plus 10 uses HIL2, and steps range 0..10. These are test controls.
The normal preview takes input through the recovered Audio process.
