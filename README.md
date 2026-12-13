# Tom and Jerry: War of the Whiskers

```diff
- WARNING! -

The ROM this repository builds cannot be 'shifted', primarily due to some hardcoded pointers which have yet
to be dumped. Thus this repository is currently in an experimental and research phase and cannot yet be used
traditionally as a source code base for general changes.
```

This repo contains a WIP decompilation of Tom and Jerry: War of the Whiskers.

It builds the following DOL:

main.dol: `sha1: a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Building

### Required tools

* [devkitPro](https://devkitpro.org/wiki/Getting_Started)
* Python3 (`pacman -S msys/python3`)
* gcc (`pacman -S gcc`)

### Instructions

1. Obtain a clean DOL of WotW and place it in the base working directory and name it `baserom.dol`.
2. Obtain a copy of the Metrowerks compiler for gamecube (version unknown) and place it in `compiler`
3. Install the ProDG compiler for gamecube (v1.2.2.33)
4. Run the `make` command

## Contributions

Contributions and PRs are welcome.

## Local research continuation

PC language, confirmed audio volume and Fight Settings now persist between
launches in `game/assets/pc_settings.bin`; see
[research/PC_SETTINGS.md](research/PC_SETTINGS.md). Campaign/unlock saves remain
unfinished. One active XInput controller can navigate menus and control the
selected actor: stick moves, A jumps, X punches, B flops, Y starts berserk,
Start pauses, LB switches actor and LT walks. Keyboard input remains available.
See [research/PC_GAMEPAD.md](research/PC_GAMEPAD.md) for complete bindings and
test limits. Multiplayer, remapping and rumble remain unfinished.

See [research/START_HERE.md](research/START_HERE.md) for the verified GTJE5L
baseline, local setup, and behaviorally tested reconstructions. The local
[native Windows development core](research/PC_PORT.md) builds with Zig and
executes the recovered RNG, events, and asset filename logic. It is not yet a
playable port.
It now also decodes 89 original textures and displays them in a native Windows
asset viewer; see [research/TEXTURES.md](research/TEXTURES.md) for verification
and launch commands.
The native text preview draws both original font styles, accented characters,
controller icons, color controls, and multiline alignment;
see [research/FONTS.md](research/FONTS.md). The example PC ports supplied for this
work are reviewed in [research/PORT_REFERENCES.md](research/PORT_REFERENCES.md).
The original mode-menu preview now loads all six languages and reproduces
label scaling, textured selection panels, shared animation, and footer prompts.
Up/Down uses six recovered linked-control navigation routines, checked with
23,240 original/native comparisons. Mode entry, availability, activation and
destination settings now pass another 3,830 comparisons. The preview uses the
recovered direction-input and language-sizing paths. OPTIONS now opens its
original root screen, checked with 3,312 input comparisons, 36 rendered cases
and six composite frames. FIGHT SETTINGS now opens with original time, rounds,
difficulty, rumble and player-marker choices, CONFIRM and B-cancel behavior.
Its entry/process routines pass 10,314 original/native comparisons and its
six-language rendering passes 36 cases. AUDIO now opens with music/effects volume
steps, live volume-state preview, CONFIRM and B-cancel behavior. Audio menu and
sound-manager volume checks pass 6,735 original/native comparisons, plus 66
render cases. Settings are held for this preview session; audio playback,
other submenus, save persistence, rumble hardware and gameplay remain pending.
The Quick Game/Tournament CPU setup now reconstructs readiness, team packing,
choice restoration, cursor movement, mode-title updates and Start/back handling.
Its 51-control selection chain, disconnect handling, grid selection, cursor
markers and readiness indicator also run natively, with 14,816 original/native
comparisons. See
[research/QUICK_MATCH.md](research/QUICK_MATCH.md) for boundaries and verification.
The control-update continuation is documented in
[research/QUICK_SELECTION.md](research/QUICK_SELECTION.md).
Mode, player type, team and one intermediate value now change through native
widget handlers, including team artwork sizing and the dispatcher, checked with
28,096 additional original/native comparisons; see
[research/QUICK_WIDGETS.md](research/QUICK_WIDGETS.md).
Character and costume selection now run natively as well, including unlock
rules, costume apply and the full twenty-sprite reset, checked with another
37,554 comparisons; see
[research/QUICK_CHARACTERS.md](research/QUICK_CHARACTERS.md).
The complete selection update chain now drives native portrait fading/scaling,
costume sparkles and the shared original RNG, with recovered sine math and
10,697 further comparisons; see [research/QUICK_FRAMES.md](research/QUICK_FRAMES.md).
Quick Game now opens as an interactive PC screen using original artwork and
fonts, four colored panels, and the blue textured background. Arrows move the
cursor, Enter/A cycles forward, Y cycles backward, Space is Start, and B goes
back. This PC composition connects the recovered selection and animation logic;
original complete render/entry reconstruction and playable matches remain pending.
Double-click `QuickGame.cmd` or run `tools/run_pc_preview.ps1 -View QuickGame`.
See [research/QUICK_SCREEN.md](research/QUICK_SCREEN.md) for scope and checks.
Start now opens the arena picker, using original default unlock flags and
illustrated level cards and titles from `LEVEL.gmf`, with the blue background.
Arrows choose, Enter/A confirms, and B restores player selection while retaining
the selected arena. All thirteen cards can render; normal navigation respects
the original unlock rules. See [research/LEVEL_ART.md](research/LEVEL_ART.md).
Native entry, unlock scanning and confirmation are checked against
the original instructions; see [research/LEVEL_SELECTION.md](research/LEVEL_SELECTION.md).
A FRIDGE TOO FAR now opens a native 3D kitchen view with original room geometry,
textures, doors and curtains. Arrows orbit, WASD pans, +/- zooms, R resets the
camera and Backspace returns to level selection. B also returns in the animation
browser. Double-click `KitchenMap.cmd` for a direct view; see
[research/KITCHEN_MAP.md](research/KITCHEN_MAP.md).
All 13 original arenas are now integrated from the maps workspace. In the level
picker, U toggles developer access to all maps; arrows choose and Enter confirms.
Backspace returns to the picker and clears the previous arena's preview state.
Each arena also has its own `*Map.cmd` launcher, including `BeachMap.cmd`,
`BoxingMap.cmd` and `HellMap.cmd`. The current Tom/Jerry controls, punches,
berserk and HUD work in every arena. These are static arena previews with
temporary cameras/spawns and conservative floor guards; hazards, full collision,
destruction and complete fights remain unfinished. See
[research/MAPS_INTEGRATION.md](research/MAPS_INTEGRATION.md).
The kitchen now includes the original detailed Tom and Jerry models and textures,
with native playback of all 89 Tom and 91 Jerry original body clips. J/K browse
Tom, N/M browse Jerry, I returns to idle, and Space pauses in the animation browser.
Press F in the kitchen for keyboard movement: Y punches (timed taps chain up
to three punches), hold WASD to run, Shift to walk,
Space to jump, release and press Space again for the second jump, then press B
for the belly flop. P/Esc opens Resume/Restart/Return and Tab switches Tom/Jerry. Backspace returns to
level selection in player control; B still goes back in menus/browser mode.
See [research/PLAYER_PUNCH.md](research/PLAYER_PUNCH.md) for the original punch
timing and verification. Punches and belly flops now connect through original
animated sockets and 3D contact gates, reduce health and trigger original hurt,
launch/flatten and defeat clips. See
[research/COMBAT_INTEGRATION.md](research/COMBAT_INTEGRATION.md) for tests and limits.
G fills the berserk meter as a preview helper; Q activates the original Tom/Jerry
startup animation, roughly 15-second timer and delayed red lighting. See
[research/PLAYER_BERSERK.md](research/PLAYER_BERSERK.md). Successful hits award meter
and berserk modifies damage. Particles, voices/effects and full original lighting
are still pending. Original menu/arena music uses the game's track assignments,
decoded local banks, looping, pause/resume and the music volume setting; see
[research/GAME_AUDIO.md](research/GAME_AUDIO.md).
The kitchen battle HUD now shows the original player portraits, colored frames,
health bars and live berserk meters for Tom (1P) and Jerry (2P). Berserk changes
the portrait and drains the lower bar; a full ready meter blinks. H toggles the
HUD. Live damage, trailing health and pain portraits now follow combat. See
[research/BATTLE_HUD.md](research/BATTLE_HUD.md).
Original numbered arrows now follow the animated Tom/Jerry joints and face the
camera. Fight Settings > Player markers controls them and persists between
launches; H controls the bottom HUD independently. See
[research/PLAYER_MARKERS.md](research/PLAYER_MARKERS.md).
Both characters use their original attack and recovery clips. See
[research/PLAYER_BELLY.md](research/PLAYER_BELLY.md).
The normal unarmed jump
uses original takeoff/fall/landing clips and recovered thrust/gravity arithmetic,
with the preview's flat-floor contact. See [research/PLAYER_JUMP.md](research/PLAYER_JUMP.md).
Movement uses the original normal movement clips, speed
caps and clocks. See [research/PLAYER_MOTION.md](research/PLAYER_MOTION.md).
Roster-based spawning, full original physics/collision and complete combat remain pending; see
[research/CHARACTER_MODELS.md](research/CHARACTER_MODELS.md).
Idle playback and timing checks are documented in
[research/IDLE_ANIMATION.md](research/IDLE_ANIMATION.md).
The complete body-clip browser is documented in
[research/CHARACTER_ANIMATIONS.md](research/CHARACTER_ANIMATIONS.md).
The original 3D arena carousel, full match loading, physics and fights remain unfinished.
Use `tools/run_pc_preview.ps1 -View MenuText` to start from the mode menu; see
[research/FRONTEND.md](research/FRONTEND.md) for checks and remaining menu work.
