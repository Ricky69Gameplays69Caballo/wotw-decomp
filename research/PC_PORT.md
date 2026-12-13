# Native Windows port development

The goal is a native Windows version using the game data from the user's own
GameCube image. A complete playable port has not been built. This document
records what actually runs and gives the next development session a concrete
starting point.

## Working executable

`build/pc/wotw_core.exe` is a native 32-bit Windows console executable, compiled
with Zig 0.15.2 targeting `x86-windows-gnu`. Its recovered C++ executes directly
on the PC. Dolphin and the original DOL are used for extraction and verification;
they are not required to run the core's self-test or view already extracted assets.
The executable includes a Win32 texture viewer and a text preview that draws
the original font, aligned text, colored highlights, and controller icons over
a game background. It displays actual game backgrounds,
portraits and menu artwork. Playable matches remain unfinished.
An additional menu preview draws the actual initialized mode labels, textured
selection panels, and footer, with recovered animation, linked-control navigation,
and six-language text. Its direction input and entry sizing use the recovered
mode logic. Mode activation/settings are verified in the development API;
the Options root, Fight Settings and Audio now open in the preview. Other children and destinations
and gameplay remain pending.
Quick Game/Tournament match setup now runs in the development API: readiness,
team packing, choice restoration, cursor movement, mode-title updates and
Start/back/modal handling. Quick Game now has an interactive PC presentation
with original portraits, panels, lettering, icons and a blue background.
Valid Start input opens a PC arena picker using original unlock rules and
localized names. Its native entry, cycle and confirmation paths are documented
in [LEVEL_SELECTION.md](LEVEL_SELECTION.md); arena geometry and match play are pending.
See [QUICK_SCREEN.md](QUICK_SCREEN.md). Its original complete render/entry
reconstruction and playable matches remain unfinished.
See [QUICK_MATCH.md](QUICK_MATCH.md) and `wotw_core --quick-match-demo`.
Its 51-control selection chain, disconnect behavior, grid selection, cursor
marker placement, readiness indicator and integrated control-update/Start flow
also run in the development API. See [QUICK_SELECTION.md](QUICK_SELECTION.md).
The widget continuation adds native mode, player type, team and intermediate
value changes, team texture refresh/sizing, and their input dispatcher, with
28,096 original/native comparisons. See
[QUICK_WIDGETS.md](QUICK_WIDGETS.md).
Character/costume input, unlock-rule checks, cycling/apply and the full reset of
twenty sprites per costume control also run natively, with 37,554 further
comparisons. See
[QUICK_CHARACTERS.md](QUICK_CHARACTERS.md).
The frame continuation now executes the complete 51-control update chain,
portrait fades/scaling and all eight embedded sparkle updates, sharing the
original RNG and a recovered bounded sine routine. It passes 10,697 additional
comparisons; see [QUICK_FRAMES.md](QUICK_FRAMES.md). The PC Quick screen connects
these updates and widget handlers to keyboard selection, with portrait fades
and scaling. Its composition is a separate PC presentation adapter.
Original entry, the costume rendering consumer and complete selection rendering
remain pending.

The 32-bit target preserves the recovered four-byte pointer layout, including
the event manager's `0x1bc` object size. Native code has ordinary host addresses.
The differential protocol's GameCube-looking addresses identify serialized
test regions; it does not execute PowerPC code or map the game into the PC process.

```powershell
& .\build\pc\wotw_core.exe --self-test
& .\build\pc\wotw_core.exe --inspect-asset .\game\assets\files 'GFX\SFX\FONT.PS2'
& .\build\pc\wotw_core.exe --inspect-asset .\game\assets\files 'GFX\FE\BG1.PS2'
& .\tools\run_pc_preview.ps1 -View Characters
& .\tools\run_pc_preview.ps1 -View Background
& .\tools\run_pc_preview.ps1 -View Fonts
& .\tools\run_pc_preview.ps1 -View Text
& .\tools\run_pc_preview.ps1 -View MenuText
& .\tools\run_pc_preview.ps1 -View QuickGame
```

The texture viewer uses Left/Right to browse textures and Esc to close. The text
preview uses Esc to close. Its launcher
hides the console and opens the viewer window. Close open viewers before
rebuilding their executable. See [TEXTURES.md](TEXTURES.md) for export commands
and the recovered format, [FONTS.md](FONTS.md) for text rendering, and
[FRONTEND.md](FRONTEND.md) for original labels. MenuText uses Up/Down to inspect
selection, L to cycle languages, and H to switch selection panels.
Enter opens QUICK GAME or OPTIONS; B/Backspace or EXIT returns to the mode menu. These are
instant PC switches; original fade transitions and other settings children remain pending.
QuickGame opens a wider 1180-by-650 client window. Double-click `QuickGame.cmd`
for the same launcher. Arrows select a field, Enter/A cycles forward, Y cycles
backward, Space is Start, and B/Backspace returns. Start checks and packs the
selection, then opens arena selection. Arrows choose an unlocked arena and
Enter/A confirms it; confirmation displays a pending-play dialog because matches remain unfinished.
The viewer sets system DPI awareness before creating a window, so its requested
760-by-620 client area uses physical pixels. At 125% desktop scaling, the earlier
DPI-unaware window was shortened to 595 client pixels and failed the capture
check; the corrected window passes dimensions and pixel comparison. This follows
the [Windows DPI API](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setprocessdpiaware);
a manifest should carry the setting when the development core gains packaging.
Window repainting now uses a reusable off-screen buffer and presents the
completed scene, letterbox and footer together. This removes the visible
background-clear step that could flash during animated redraws. Capture tests
also verify 24 redraws/resizes, restored pixel equality and retained GDI-object
usage; see [WINDOW_PRESENTATION.md](WINDOW_PRESENTATION.md).

Run `tools/run_research.ps1` to extract/verify the DOL, rebuild the PC core,
run all three differential suites, prepare the frontend/font assets, verify
texture metadata and pixels, extract font metrics, compare text layout and widths
with the original game, verify localization and frontend label text, test the
native windows, compare linked-control navigation and mode entry/activation,
and write the reports.
The local tool paths are in the ignored `tools/local/research-config.json`.

| Recovered subsystem | Routines | Compared calls on each target |
| --- | ---: | ---: |
| Random generator and wrappers | 6 | 56,702 |
| Event manager | 10 | 24,757 |
| Asset filename conversion | 1 | 2,193 |
| Total | 17 | 83,652 |

Each target is compared with the original DOL instructions under Unicorn.
For native Windows, tests launch the actual compiled executable. RNG checks
compare return bits and all state; event checks compare persistent object
state and 3,096 callback invocations, including nested native operations.
Filename checks compare complete output/input buffers and guard bytes.
Finite testing does not establish complete equivalence or whole-game correctness.

`build/pc/build.json` records the compiler command, source hashes, and executable
hash. Verification rejects a stale build. `build/research/summary.json` also
rejects stale source, executable, and inspected asset hashes.

## Asset access recovered

The previously unnamed `func_8000C1DC`, at `0x8000c1dc..0x8000c314`, copies and
uppercases the logical filename, examines the suffix after the **first** period,
converts the aliases below, and changes backslashes to forward slashes.
The actual alias literals are at `0x800f0d7c..0x800f0da8` in the verified DOL.

| Logical suffix | Disc suffix |
| --- | --- |
| `PS2` | `GMF` |
| `PSD` | `GCD` |
| `PSH` | `GCH` |
| `PSK` | `GCK` |
| `BAD` | `GAD` |

For example, startup's `GFX\SFX\FONT.PS2` becomes `GFX/SFX/FONT.GMF`.
The PC file-access adapter uses this same reconstructed routine after validating
its input. The original assumes a period exists and provides no output capacity
check. Differential verification covers ASCII inputs containing a period and
separate buffers; invalid paths are rejected by the new PC adapter.

The local asset subset lives under `game/assets/files/GFX/FE` and
`game/assets/files/GFX/SFX/FONT.gmf`. Nineteen GMF2 containers totaling
8,542,144 bytes passed native path conversion, file access, magic and length
checks. Six disposable malformed-header/path cases confirm rejection behavior.
Their hashes and first 16 big-endian header words are recorded in
`build/pc/asset-verification.json`.

The PC executable decodes 89 textures from the 16 texture-only containers.
Supported formats are GameCube CMPR, RGBA8, and C8 with RGB5A3 palettes. The
reader uses explicit big-endian offsets, validates bounds, and preserves the
original loader's texture and palette locations. Mesh, material, and animation
decoding remain unfinished; three geometry-bearing containers are rejected
explicitly by the texture reader.

`tools/trace_gmf.py` executes the original `func_800B2958` with bounded file
reader/allocation callbacks and records its GX texture setup calls. All native
texture metadata matches those records. `tools/verify_textures.py` compares every
decoded RGBA byte with a separately compiled, pinned Dolphin software decoder:
4,628,480 asset pixels, or 5,152,896 including mipmap and CMPR fixtures. This is
texture decoding verification, not verification of the original GPU or game
frame renderer. Results are in `build/pc/texture-verification.json`.

Observed GMF2 fields:

| Byte offset | Current evidence |
| --- | --- |
| `+0` | ASCII `GMF2`; the original reader also accepts `GMF1` |
| `+4` | Big-endian word, value 4 in this extracted subset; purpose unresolved |
| `+8` | Big-endian word, `0xffffffff` in this subset; purpose unresolved |
| `+12` | Big-endian word equal to the file's byte length in all 19 samples |
| `+16` | Start of the 48-byte GDS header for GMF2 |

The original reader consumes four magic bytes, two additional words, and an
extra word for GMF2 before reading that 48-byte header. The relevant instructions
are at `0x800b2a28..0x800b2ae8`. GMF1 has a different layout and is not supported
by the current PC inspector. No version meaning is assigned to the word at `+4`.

## Startup and loader map

`tools/analyze_startup.py` records 285 direct callsites across ten selected
startup/loader functions, confirming upstream assembly address comments against
the DOL. The report is a static inventory, not a complete runtime call graph.
It lists indirect callsites but does not resolve all their targets.

| Function | Address | Port relevance |
| --- | --- | --- |
| `main_` | `0x8000f110` | Calls runtime startup, game initialization, then process/render loop |
| `APP_Initialise` | `0x8000cdf4` | Heap/platform setup, rendering setup, global objects, handlers, RNG seed, font loading |
| `APP_Process` | `0x8000d8d4` | Main update/state transition path |
| `APP_Render` | `0x8000d2b4` | Main frame rendering path |
| `APP_LoadGDS` | `0x8000c440` | Clears a GDS object, loads bytes, invokes memory reader, resets temporary heap |
| `APP_FastLoadFromCD` | `0x8000c36c` | Converts filename, tries game cache, otherwise opens/seeks/reads/closes the file |
| `APP_LoadGDSFromMemory` | `0x8000c114` | Supplies `APP_GetBytesFromMemory` as the reader callback |
| `PSR_ReadGDS` | `0x800b269c` | Wrapper around the main GDS reader |
| `func_800B2958` | `0x800b2958` | Main GDS parser; texture-only path recovered, geometry path pending |
| `sceSifLoadModule` | `0x800c71dc` | GameCube compatibility stub, returns zero |

The startup strings still mention four PS2 `.irx` modules. The actual
`sceSifLoadModule` body is only `li r3, 0; blr` (bytes `386000004e800020`),
so those calls do not load modules in this GameCube build. Conversely,
`sceOpen` at `0x800c7444` calls the GameCube DVD functions: its name alone
does not establish that it is a stub. PC file access needs a real replacement.

## Original font on PC

`tools/trace_fonts.py` executes the original font initialization at `0x8000ab50`
and captures text draw requests at the graphics boundary. The native font code
in `port/font.cpp` reconstructs 124 primary and 50 accent records, lookup tables,
and the supported text layout and width paths. Both FONT (gold) and FONG
(silver/white) styles draw from the original atlases. The extracted metrics stay
under ignored game data; the PC executable does not need the DOL to display them.

`tools/verify_fonts.py` checks 1,820 text cases against the original instructions:
11,278 quads and 1,820 widths match, including colors and float bit patterns.
Another 888 cases compare 5,621 quads from the original formatted wrapper's
alignment, including empty-line behavior and stateful icons across lines.
The native API accepts text after printf expansion; original vsprintf/strtok
execute in the verification trace. The 640-by-480
preview also passes a 307,200-pixel comparison against an independent raster
adapter fed by the original draw requests. A visible Win32 window is checked.
The raster policy is new PC code; original GPU sampling is not verified.
Persistent font state across separate draw calls and actual menu state remain
unfinished. Font results are separate from the 17
complete isolated routines above.

## Original localization and labels on PC

`port/frontend.cpp` loads 1,644 localized string records from ignored extracted
data and reproduces FE_CLabel text, selection panels, shared panel/alpha
animation, suffix concatenation, visibility, colors, and both font styles. The menu preview
uses records recovered by executing the original constructor and initialization.
Its footer includes the localized original A-button prompt. Inspection keys
cycle selection, language, and panel texture; they do not start a match.

The frontend suite passes 2,394 lookups and 2,080 label cases with 38,204 quads,
plus 987 full panel/alpha/footer cases (15,453 quads), six composite frames (1,843,200 pixels),
and a native window/input check. Six recovered control-navigation routines pass
23,240 native/original comparisons, including shared player cursors, disabled
and blocked entries, wrapping, and 16,388 sound requests. Up/Down now uses those
routines through the recovered mode process path. Mode entry, availability,
activation, timeout, and destination settings pass 3,830 further native/original
comparisons, including 512 stateful steps and all seven mode selections.
Interactive entry and language changes apply the original label heights and scale
reset. The Options root passes 3,312 process comparisons, 34,321 key/sound effects,
36 rendered cases (3,168 quads), six composite frames (1,843,200 pixels), and a
visible Windows transition/reentry check. Persistent controller-icon sizes now
carry across menu draws and frames. Hardware controller polling, original fade
transitions, other settings children, other destinations and gameplay remain pending.
Fifty-four long multiline dialog records are tested unselected
because the original selected width helper would overflow its stack buffer.
See [FRONTEND.md](FRONTEND.md) for addresses, extracted format, and test scope.

The four example ports supplied by the user are reviewed at pinned commits in
[PORT_REFERENCES.md](PORT_REFERENCES.md). They guide the platform boundary and
renderer investigation; their backends have not been integrated into this build.

## Fight Settings on PC

Enter OPTIONS, then FIGHT SETTINGS. Up/Down selects a row; Left/Right changes
its value, and Enter also advances the selected value. Select CONFIRM and press
Enter to apply all five choices to this preview session. B/Backspace cancels;
reentry restores the applied values. Time has 60/90/120/unlimited choices,
rounds has 1/3/5, difficulty has easy/medium/hard, and rumble/player markers
have on/off. L reruns entry with the next language; H inspects panel textures.

`port/fight_settings.cpp` recovers entry `0x80022034` and process `0x8002260c`.
The verification executes the original constructors and initialization to
extract its graph and nine label records. Entry/process pass 10,314 calls with
226,989 input/sound effects; 36 render cases compare 4,158 quads and six
composites compare 1,843,200 pixels. A 22-key Win32 test covers confirm,
cancel, reentry and language inspection. These results are independent of
the 17 isolated routines. The original frontend fade, disk saves, actual rumble,
other menus and gameplay remain unfinished. The preview starts with a test
configuration (90 seconds, three rounds, medium, rumble and markers on);
the game's full startup/default-loading path has not been recovered.

## Audio settings on PC

Enter OPTIONS, then AUDIO. Up/Down selects MUSIC, EFFECTS or CONFIRM.
Left/Right and Enter change a volume row through the original 0..10 displayed
steps, wrapping at each end. Each step requests a preview gain change; CONFIRM
applies the two values to the session configuration. B/Backspace restores the
previously applied gains and returns to Options. The preview keeps an explicit
runtime gain state so this restore behavior is testable, although sound playback
has not been added. Its initial 0.8/0.8 values are test fixtures, not recovered
boot/save defaults. L reruns entry for language inspection.

`port/audio_menu.cpp` recovers entry `0x80022b34`, process `0x80022e38`, and
sound-manager volume setter `0x8007ad0c`. The suite compares 6,735 calls,
148,551 ordered boundary effects, 66 render cases (3,400 quads), six composites
(1,843,200 pixels), and an 18-key Windows confirm/cancel/reentry check.
Entry rounding is checked around every half-step threshold; the setter is
checked with valid gains, signed zero, subnormals, out-of-range values,
infinities and NaN. Its hardware mixer calls are boundary observations;
audio decoding/playback, saving and original transitions remain unfinished.
See [FRONTEND.md](FRONTEND.md) for object layout, addresses and protocols.

## Next implementation targets

1. Continue destination 11 from `port/quick_match.cpp`, `port/quick_selection.cpp`
   and `port/quick_widgets.cpp`. Match setup, the control-update chain and
   mode/type/team handlers are native; constructor/init are traced.
   Character/costume handlers also run natively in `port/quick_characters.cpp`.
   The linked animation update, portrait frames and costume sparkles now run
   natively in `port/quick_frames.cpp`; see [QUICK_FRAMES.md](QUICK_FRAMES.md).
   Recover original entry and complete selection rendering, including the five
   costume-artwork sprites, linked render methods and modal.
   Connect general persistent font state to the menu object.
2. Recover geometry/material records in `func_800B2958`. The title artwork in
   `WARTITLE.gmf` and `REDWAR.gmf` uses this currently unsupported path.
3. Recover the frontend state machine, timing and controller adapters, then
   integrate the remaining menu behavior. Trace global-object construction before attempting
   to call the whole original initialization path.
4. Tom and Jerry's detailed meshes now play all original body animations
   in the native kitchen; see [CHARACTER_MODELS.md](CHARACTER_MODELS.md).
   Keyboard idle/walk/run movement uses original state bindings and speed caps;
   see [PLAYER_MOTION.md](PLAYER_MOTION.md). Recover full acceleration/collision,
   other animation states and fight state, then
   grow toward a playable arena and complete game behavior, including audio.
   Normal unarmed jumping is now available on Space in player mode, with P
   to pause. Its original thrust/gravity and jump/fall/landing bindings are
   covered by [PLAYER_JUMP.md](PLAYER_JUMP.md); contact still uses the flat-floor preview.
   Second jump and belly-flop descent/recovery now use the original clips and
   recovered physics; press Space, release/repress Space, then B. See
   [PLAYER_BELLY.md](PLAYER_BELLY.md). Damage and knockback remain pending.
   Y now plays the original ground punch chains; see [PLAYER_PUNCH.md](PLAYER_PUNCH.md).
   G refills the preview berserk meter and Q activates its original startup,
   timed state and delayed red lighting; see [PLAYER_BERSERK.md](PLAYER_BERSERK.md).
   The kitchen now overlays the original Quick Game battle HUD for its two
   real actors, with live berserk fill/countdown, normal/berserk/pain portraits,
   health and trailing-fill fields. Health remains full until damage is ported.
   H hides/shows the HUD. See [BATTLE_HUD.md](BATTLE_HUD.md).
   All 13 original static/healthy arenas are now available, with corrected
   preview floor selections, spawns and cameras and independent original HUD
   container bindings. U in the picker toggles developer access. Full terrain
   collision, scenery/hazards/destruction and match simulation remain pending;
   see [MAPS_INTEGRATION.md](MAPS_INTEGRATION.md).

The legacy GameCube compilers are relevant to byte-for-byte GameCube matching.
They are not needed for the current native Windows build. The production
matching sources and assembly stay separate from the tested PC candidates.
