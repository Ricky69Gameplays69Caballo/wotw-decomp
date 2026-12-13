# Interactive PC Quick Game screen

Implemented 2026-10-12 in `port/quick_screen.cpp` and connected to the Mode
menu through destination 11. The user's screenshot supplies the composition:
four tall purple/red/yellow/green panels, gold headings, character portraits,
player types, teams, six lightning icons, costume icons, cursor marker and
footer prompts. The requested blue background is the game's `BG1.gmf` texture.
The screen uses original decoded `FE.gmf` art and font/controller atlases.
The selected burst is tinted gold in the PC compositor to follow the reference.

## Launch and controls

Double-click `QuickGame.cmd` in the repository, or run:

```powershell
.\tools\run_pc_preview.ps1 -View QuickGame
```

`-View MenuText` opens the Mode menu; select QUICK GAME and press Enter.
The direct launcher uses a 1280-by-656 scene in an initially 1180-by-650 Win32
client area. Resizing preserves the scene aspect. When entered from the older
Mode preview window, Quick Game is letterboxed in that window's 640-by-480 scene.
The window composes its complete client area into a reusable off-screen bitmap,
then copies it to the visible window once per repaint. See
[WINDOW_PRESENTATION.md](WINDOW_PRESENTATION.md) for the flicker fix and checks.

| Key | Action |
| --- | --- |
| Arrows | Move the first player's cursor through the original grid |
| Enter / A | Cycle the selected field forward; dismiss a dialog |
| Y | Cycle backward |
| Space | Start: validate, pack the match choices and open arena selection |
| B / Backspace | Back to Mode, or dismiss the current dialog |
| L | Cycle the six original languages |
| Esc | Close the window |

The keyboard supplies one connected pad. Other slots begin as CPU players.
Types cycle between Human/CPU/Off according to the recovered connection rules;
teams change panel artwork. The top-left field cycles Melee/Team/Tag through
the original handler. Character, costume and lightning fields use their native
handlers. The adapter starts with the original default unlock table: Tom and
Jerry, one costume each. There is no save import or unlock editor.

Start executes native readiness and match packing. Original rejection messages
appear for invalid choices. Valid choices open the arena picker; arrows cycle
unlocked arenas, Enter/A confirms, and B restores player selection. A Fridge Too
Far opens the native 3D kitchen view; Backspace returns to the selector. B also
returns in the animation browser, and performs the belly flop in player control.
All 13 arenas now open native previews; U in the picker toggles developer access
to the locked maps. Each map preserves the current character controls and HUD.
See [MAPS_INTEGRATION.md](MAPS_INTEGRATION.md).
See [LEVEL_SELECTION.md](LEVEL_SELECTION.md) and [KITCHEN_MAP.md](KITCHEN_MAP.md).
Keyboard locomotion, normal/second jump and belly-flop motion are implemented;
see [PLAYER_BELLY.md](PLAYER_BELLY.md). Full original collision, damage and combat
remain unfinished.

Updated 2026-10-13: the arena picker uses the reference's illustrated strip,
original LEVEL.gmf title/layer meshes, blue background and corner B/A prompts.
All thirteen cards render, including original sky atlas offsets and paired C8
palettes. Back and Start retain the selected arena. See [LEVEL_ART.md](LEVEL_ART.md).

## State and presentation boundaries

`tools/trace_quick_screen.py` exports original constructor/init data into the
ignored `GFX/FE/quick_screen.bin`. It normalizes texture identities and pointers
into the already verified frame protocol, supplies the original default unlock
rules, and initializes the keyboard session to the reference's four Tom choices
and one blue lightning bolt. `load_quick_screen` checks the size, header, decoded
state and actual texture dimensions before accepting it.

The executable runs ordinary native C++ selection and frame code. It does not
execute PowerPC, use Dolphin for display, or read `baserom.dol` at runtime.
It advances the existing 51-control walker, portrait fade/scaling, sparkle state,
shared RNG and recovered sine math. The PC compositor reads portrait colors and
both scale axes. Gold text and button prompts come from the original localization
and font layout, fitted to the PC panel widths in six languages.

This is **PC presentation**, not a reconstructed original Quick render body or
an original-render differential result. The PC panel positions, gold burst tint,
fixed default costume art, marker placement and dialogs are composition choices.
Original entry geometry, complete render dispatch, costume render/cache consumer,
GPU sampling and modal font-state behavior remain decompilation targets described
in [QUICK_FRAME_NEXT.md](QUICK_FRAME_NEXT.md). Existing recovered CPU behavior is
kept in its own modules and verified by their original/native comparisons.

## Verification

`tools/verify_quick_screen.py` compares the exported state to a fresh original
constructor export, runs native interaction assertions and drives real Win32 key
events through the integrated menu window. It exercises character cycling and
fade completion to Jerry, CPU/Off cycling, team and lightning changes, all three
modes, costume selection, Start rejection/dismissal, valid Start packing and the
pending-play dialog, Back/reentry through original Mode activation, language
propagation, six-language rendering, and 220 idle frames. Capture dimensions,
visibility, paint and image changes are checked. No matching-render count is
assigned to this presentation suite.

Ignored outputs:

- `build/pc/quick-screen-verification.json`
- `build/research/quick-game-blue.png`
- `build/research/quick-game-blue.png.jerry.png`
- `build/research/quick-game-blue.png.levels.png`
- `build/research/quick-game-blue.png.beach.png`
- `build/research/quick-game-window.png`
- `build/research/quick-screen-full-run.log`

The combined research status requires this suite's current source, asset and
executable hashes. `tools/run_research.ps1` rebuilds and verifies the preceding
CPU/texture/font/menu suites as well as this presentation suite.

The initial screen's full runner passed on 2026-10-12. That baseline executable
SHA-256 is `23bb3c233724ba0bf6f3253aa57a618c2febfe74a4be2ead7c6a1edd1f5e34c1`.
The combined `build/research/summary.json` includes `native_quick_screen` with
the presentation checks and explicit original-render/gameplay boundaries.
