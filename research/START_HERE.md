# Local decompilation work

Started 2026-10-08 from [cohaereo/wotwdecomp](https://github.com/cohaereo/wotwdecomp),
commit `0a0e1b2` (2024-01-01). The checkout retains its upstream Git history.

Your image is `Z:\Emuladores\Dolphin\Juegos\Tom and Jerry in War of the Whiskers (USA).rvz`.
DolphinTool identifies it as GameCube `GTJE5L`, NTSC-U, revision 0. Its extracted
executable has SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`, exactly the
upstream target. The local copy is `baserom.dol`; the input RVZ is untouched.

The 2026-10-15 increment connects normal Tom/Jerry contact, live damage/HUD,
hurt/launch/flatten and defeat clips, combat meter awards, a PC pause menu and
original menu/arena music. Start with [COMBAT_INTEGRATION.md](COMBAT_INTEGRATION.md)
and [GAME_AUDIO.md](GAME_AUDIO.md). The parent workspace's `things to do.txt`
tracks remaining work. Old exhaustive reports are historical whenever their
executable hash differs; focused current reports do not relabel those results.

## What has been added

The next 2026-10-15 increment adds [PC preferences](PC_SETTINGS.md) and a basic
[XInput controller adapter](PC_GAMEPAD.md). The parent checklist now orders
smaller independent steps before larger systems. Settings progression/unlock
saves, full analogue/remapping/rumble and multiplayer remain separate work.

- Safe, repeatable executable extraction and hash verification (`tools/setup_local.py`).
- A validated DOL reader and local section manifest (`tools/dol.py`, `game/manifest.json`).
- C++ behavioral reconstructions of all six RNG routines (`research/rng_candidates.cpp`).
- C++ reconstruction and verification of the ten event-manager routines
  (`research/event_candidates.cpp`, details in [EVENTS.md](EVENTS.md)).
- Corrected the production event-manager header to its verified `0x1bc` layout.
- Compilation to PowerPC and direct differential testing against your original executable.
- A native Windows x86 executable built from the same C++ routines, also tested
  directly against the original executable.
- Recovered the asset filename conversion routine and added a PC file-access adapter.
- Repeatable extraction and native inspection of 18 frontend and one font GMF2 containers.
- A portable GMF2 texture reader and decoder for 89 textures in 16 containers,
  checked against the original loader and an independent Dolphin decoder.
- A native Win32 asset viewer with texture navigation and PNG export.
- Recovered original font setup, 174 glyph records, both font styles, and a
  native text preview checked against original draw requests and string widths,
  including color controls, controller icons and multiline alignment.
- Recovered six-language localization and original frontend labels, textured
  selection panels, shared animation, and footer, with a native menu preview.
- Recovered six linked-control navigation routines, with wraparound, eligibility
  checks and player cursors, connected to the preview's Up/Down keys.
- Recovered mode entry, team availability, input/activation, timeout and destination
  settings; connected direction input and language sizing to the preview.
- Recovered Options root layout, linked rendering, input and destination IDs,
  with working mode/Options entry and return and persisted controller-icon sizes.
- Recovered Fight Settings construction, entry, value cycling, confirm/cancel,
  and six-language rendering, connected to the Options screen with session values.
- Recovered Audio construction, entry rounding, volume cycling, confirm/cancel,
  and the sound-manager volume setter, connected to Options with session values.
- Recovered Quick Game/Tournament match setup, with readiness, packing/restore,
  cursor movement, mode-title changes and Start/back/modal handling.
- Recovered the 51-control Quick selection chain, disconnect handling, grid
  selection, cursor markers, readiness highlighting and integrated update/process;
  the legacy selection API retains its dispatcher boundary for comparison.
- Recovered Quick mode, player type, team and intermediate-value handlers, team
  texture refresh/sizing and the dispatcher, integrated into the native update
  sequence; see [QUICK_WIDGETS.md](QUICK_WIDGETS.md).
- Recovered character and costume cycling/input, unlock-rule checks, apply and
  the complete twenty-sprite reset, integrated into native dispatch/update;
  see [QUICK_CHARACTERS.md](QUICK_CHARACTERS.md).
- Recovered the 51-control frame traversal, portrait fading/scaling, all eight
  sparkle updates, shared RNG state and bounded original sine; see
  [QUICK_FRAMES.md](QUICK_FRAMES.md).
- A static startup/asset-loader call inventory (`build/research/startup.json`).
- The original kitchen geometry and healthy pieces in a native 3D preview,
  now with detailed original Tom/Jerry models and default idle animations; see
  [KITCHEN_MAP.md](KITCHEN_MAP.md) and [CHARACTER_MODELS.md](CHARACTER_MODELS.md).
- Original RNG/event-manager disassembly generation and a single-command local runner.
- Original Quick Game battle HUD art and bottom-row layout, with independent
  Tom/Jerry health/trailing-fill fields and live berserk bars/portraits. H toggles
  the overlay; normal unarmed damage now drives the bars. See [BATTLE_HUD.md](BATTLE_HUD.md).
- All 13 original static arenas imported from the separate maps workspace,
  integrated with current Tom/Jerry controls and per-arena original HUD assets.
  U in the arena picker toggles developer access; each map also has a standalone
  launcher. See [MAPS_INTEGRATION.md](MAPS_INTEGRATION.md).

The candidates are kept separate from the production object list. They are
behaviorally verified for the tested cases, but **not instruction-matched**.
The Windows executable is a development core with a working asset viewer.
Menus, game frame rendering, and playable matches remain unfinished. See
[PC_PORT.md](PC_PORT.md) for its scope and next targets, and
[TEXTURES.md](TEXTURES.md) and [FONTS.md](FONTS.md) for rendering milestones.
See [FRONTEND.md](FRONTEND.md) for localized labels and the mode-text preview.
The user-supplied example ports are reviewed in [PORT_REFERENCES.md](PORT_REFERENCES.md).

## Run on this computer

In the `wotwdecomp` directory, run:

```powershell
& .\tools\run_research.ps1
# After the build/checks, launch an interactive preview:
& .\tools\run_pc_preview.ps1 -View Characters
& .\tools\run_pc_preview.ps1 -View Text
& .\tools\run_pc_preview.ps1 -View MenuText
```

The ignored `tools/local/research-config.json` contains this computer's paths.
The runner builds `build/pc/wotw_core.exe`, verifies the original, reconstructed
PowerPC, and native Windows code, then prepares the menu/font assets and verifies
native texture decoding, font metrics/layout, localization, frontend labels,
linked-control navigation, mode entry/activation, and window painting/input.
Font setup writes `game/assets/files/GFX/SFX/font_metrics.bin` from the verified DOL.
Reports go to `build/research/rng-verification.json`,
`build/research/event-verification.json`, and `build/research/asset-path-verification.json`.
Original instructions are saved as
`rng-original.dump` and `events-original.dump` in the same directory.
The reports include source hashes, tool
version, compiler/linker commands, dependency versions, and comparison counts.
`build/research/summary.json` combines the suites only when their reports still
match the current executable and source files. For native results it also checks
the Windows executable's hash, its build's source hashes, and the extracted asset hashes.
A failed verification run invalidates its old passing report.
The current total is **17 routines and 83,652 compared calls per target**, plus
inspection of 19 GMF2 containers. Texture checks cover 89 textures in 16 of those
containers, comparing 5,152,896 pixels including synthetic fixtures. The real
asset subset accounts for 4,628,480 of those pixels. These counts cover isolated
routines and texture decoding, not a percentage of the whole game.
Font checks separately cover 1,820 text cases, 11,278 drawing quads, 1,820 string
widths, 888 formatted alignment cases with 5,621 quads, and 307,200 preview pixels.
Results are in `build/pc/font-verification.json`. The native formatted API accepts
text after printf expansion. Original GPU rendering, actual menu states, and
persistent font state across separate draw calls remain outside that scope.
Frontend checks separately cover 1,644 localized records, 2,394 lookups,
2,080 text-label cases with 38,204 quads, 987 full panel/alpha/footer cases
with 15,453 quads, and
six composite frames with 1,843,200 pixels.
Results are in `build/pc/frontend-verification.json`. Destination screens,
general persistent font state, and playable matches remain pending.
Navigation checks separately cover six routines and 23,240 native/original calls,
all 510 eligibility masks for one through eight controls, 4,096 stateful steps,
16,388 sound requests, and 13 rejected malformed inputs. Results are in
`build/pc/menu-navigation-verification.json`. Audio submission is captured;
effects/voice submission and hardware controller polling remain pending; music
playback is now connected through the separate [GAME_AUDIO.md](GAME_AUDIO.md) adapter.
Mode checks separately cover 2,116 entry and 1,714 process calls (3,830 total),
512 stateful steps, full frontend settings and 25,336 ordered boundary effects.
Results are in `build/pc/mode-menu-verification.json`. Entry sizing and direction
input run in the preview; activation destinations are verified API outputs,
with the Options root, Fight Settings and Audio now implemented; other children remain pending.
Options checks cover 3,312 process calls, 1,024 stateful steps, 34,321 boundary
effects, 36 rendered cases (3,168 quads), and six composite frames (1,843,200 pixels).
Results are in `build/pc/options-menu-verification.json`, including graph/data
rejection and a visible Windows Mode/Options reentry check.

Fight Settings checks cover 1,096 entry and 9,218 process calls (10,314 total),
1,024 stateful steps, 226,989 ordered input/sound effects, 36 rendered cases
(4,158 quads), and six composite frames (1,843,200 pixels). Seven malformed
state requests and seven malformed asset files are rejected. A visible Win32
check dispatches 22 keys through value changes, CONFIRM, cancel and reentry.
The report is `build/pc/fight-settings-verification.json`.

Audio checks cover 850 entry, 5,764 process and 121 sound-manager volume-setter
calls (6,735 total), 1,024 stateful steps, and 148,551 ordered input/sound/mixer
boundary effects. Sixty-six rendered cases compare 3,400 quads and six composites
compare 1,843,200 pixels. Nine malformed protocol states and eight malformed
assets are rejected. An 18-key Win32 test covers wrapping, confirm, cancel,
reentry, session/runtime values and language inspection. The report is
`build/pc/audio-menu-verification.json`. Normal original music playback now uses
the runtime music gain during slider preview and the saved gain after confirm/cancel;
see [GAME_AUDIO.md](GAME_AUDIO.md). Effects/voices remain pending.

Quick widget checks cover 28,096 native/original comparisons across mode, type,
team, intermediate value, team-image refresh, dispatch and integrated update/
process, including 262,765 ordered effects, 1,024 stateful steps and twelve
malformed requests. The report is `build/pc/quick-widget-verification.json`.
Character/costume checks add 37,554 comparisons and 252,201 ordered effects,
all 2,047 nonempty unlock masks, 512 stateful steps and nineteen malformed or
unreachable requests rejected atomically. The report is
`build/pc/quick-character-verification.json`. Complete selection rendering,
entry and later widget updates remain unfinished; see
[QUICK_CHARACTERS.md](QUICK_CHARACTERS.md).

Quick frame checks add 10,697 comparisons and 276,225 ordered effects, including
8,857 exact sine cases, full 624-word RNG state, 256 stateful process steps and
seventeen rejected malformed/out-of-domain inputs. The report is
`build/pc/quick-frame-verification.json`. Frame updates now run natively;
complete selection rendering/entry and playable matches remain unfinished.

## Set up another computer

1. Create a Python virtual environment and install `tools/requirements-research.txt`.
2. Supply your local game image and DolphinTool. ISO/GCM input works directly.
3. Obtain Zig 0.15.2 and an LLVM `ld.lld` with PowerPC support.
4. Create `tools/local/research-config.json` with absolute paths:

```json
{
  "python": "C:/path/to/venv/Scripts/python.exe",
  "image": "Z:/path/to/your/game.rvz",
  "dolphin_tool": "Z:/path/to/DolphinTool.exe",
  "zig": "C:/path/to/zig.exe",
  "ld_lld": "C:/path/to/ld.lld.exe"
}
```

Or run the tools directly:

```powershell
python tools/setup_local.py --image "your game.rvz" --dolphin-tool "DolphinTool.exe"
python tools/build_pc_core.py --zig "zig.exe"
python tools/verify_rng.py --zig "zig.exe" --ld-lld "ld.lld.exe" --native-exe "build/pc/wotw_core.exe"
python tools/verify_events.py --zig "zig.exe" --ld-lld "ld.lld.exe" --native-exe "build/pc/wotw_core.exe"
python tools/verify_asset_paths.py --zig "zig.exe" --ld-lld "ld.lld.exe" --native-exe "build/pc/wotw_core.exe"
python tools/prepare_pc_assets.py --image "your game.rvz" --dolphin-tool "DolphinTool.exe" --native-exe "build/pc/wotw_core.exe"
python tools/verify_textures.py --zig "zig.exe" --native-exe "build/pc/wotw_core.exe"
python tools/verify_fonts.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_frontend.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_menu_navigation.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_mode_menu.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_options_menu.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_fight_settings.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_audio_menu.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_quick_match.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_quick_selection.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_quick_widgets.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_quick_characters.py --native-exe "build/pc/wotw_core.exe"
python tools/verify_quick_frames.py --native-exe "build/pc/wotw_core.exe"
python tools/analyze_startup.py
python tools/disassemble_rng.py
python tools/disassemble_events.py
python tools/research_status.py
```

Paths must identify actual executable files. Bare names are not searched on PATH.
Compressed-image setup temporarily needs roughly 1.5 GB of free space for an ISO;
that temporary conversion is automatically removed after extraction.
The first texture check downloads three hash-checked source files from a pinned
Dolphin commit to build an independent reference decoder. These GPL source
files and their reference executable remain in ignored local tool storage and
are not linked into the native viewer. Subsequent checks reuse the cache.

The Zig Windows archive came from the [official release index](https://ziglang.org/download/index.json):
`zig-x86_64-windows-0.15.2.zip`, SHA-256
`3a0ed1e8799a2f8ce2a6e6290a9ff22e6906f8227865911fb7ddedc3cc14cb0c`.
The existing AMD LLVM compiler lacks the PowerPC backend, so Zig compiles the
candidates; the existing AMD LLVM `ld.lld` links them. No global installation or
PATH change was made.

## Optional original GameCube matching build

The upstream full-game Makefile requires devkitPPC's assembler, GNU make and
supporting shell tools, ProDG GameCube `ngccc.exe` v1.2.2.33, and a compatible
Metrowerks `mwldeppc.exe`. The proprietary compiler binaries were not found in
the inspected local locations. The exact Metrowerks version remains unresolved
in the upstream README. Its `compiler/README.md` also contains a reference to an
Animal Crossing workaround, so it should not be treated as evidence of the
correct compiler for this game.

LLVM behavioral testing does not establish that the legacy build can reproduce
the original DOL. The upstream README also warns about hardcoded pointers and
shifting code/data addresses. A full rebuild and hash check are required before
integrating new code into that matching build. The native PC development core
uses its own build and does not require these proprietary compilers.

## Next milestones

1. Continue from verified mode activation in `port/mode_menu.cpp`:
   continue the shared Quick Game/Tournament destination (11) from
   `port/quick_match.cpp`, `port/quick_selection.cpp`, `port/quick_widgets.cpp`
   and `port/quick_characters.cpp` / `port/quick_frames.cpp`; see
   [QUICK_FRAMES.md](QUICK_FRAMES.md).
   Match setup, the control-update chain and all widget input handlers are native;
   frame updates, portrait fades and sparkle animation are native too.
   An interactive PC Quick composition now uses original assets and keyboard
   input; launch `QuickGame.cmd`, see [QUICK_SCREEN.md](QUICK_SCREEN.md).
   Recover original entry and full rendering (including costume artwork and modal),
   integrating the verified rendering with general persistent font state.
2. Quick Game now reaches a PC arena picker through native entry, unlock scans
   and confirmation; see [LEVEL_SELECTION.md](LEVEL_SELECTION.md). Continue
   loading destination 22 and recover the remaining GMF2 geometry/material paths,
   including full arena meshes. Static illustrated cards/title meshes now render
   natively from original geometry exports; see [LEVEL_ART.md](LEVEL_ART.md).
   The kitchen now has a native 3D room view reached from confirmation, with
   original static/healthy meshes and an inspection camera. Continue original
   camera/materials, damage/prop state, collision and player simulation; see
   [KITCHEN_MAP.md](KITCHEN_MAP.md).
3. Recover the frontend state machine and platform initialization, supplying
   PC input, timing, and audio adapters.
4. All original Tom/Jerry body clips now play natively. F enables keyboard
   idle/walk/run movement with original speed caps and a rendered-floor guard;
   see [PLAYER_MOTION.md](PLAYER_MOTION.md). Recover full player physics/collision,
   props and fight logic toward a playable match. Normal unarmed
   jumping now uses recovered thrust/gravity and jump/fall/landing clips with
   guarded flat-floor contact; see [PLAYER_JUMP.md](PLAYER_JUMP.md).
   Second jump and belly-flop descent/recovery now use Space, release/repress
   Space, then B; see [PLAYER_BELLY.md](PLAYER_BELLY.md). Normal unarmed damage
   and kick forces are now connected; full collision/motor processing remains.
   Normal ground punching now uses Y with original three-punch chains and
   combo-lock timing; see [PLAYER_PUNCH.md](PLAYER_PUNCH.md). Current focused
   validation is separate from the earlier full belly-flop regression.
   Tom/Jerry berserk now uses G for a preview meter refill and Q for the original
   activation clip, timed mode and delayed red lighting; see
   [PLAYER_BERSERK.md](PLAYER_BERSERK.md). Combat awards and damage are connected
   for the two current actors; see [COMBAT_INTEGRATION.md](COMBAT_INTEGRATION.md).

Original-compiler instruction matching can proceed separately when compatible
tools become available; it is not a prerequisite for this PC-port work.

Game images, extracted executable/data, dependencies, and generated output are
ignored by Git. Source changes and research notes remain reviewable in this checkout.
