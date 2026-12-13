# Quick Game battle HUD

The native kitchen now displays Tom as 1P and Jerry as 2P, using original player
numbers, portrait rings, portraits, health/berserk frames and cropped fills.
Only the two actors currently spawned in the preview receive panels. Roster,
team and costume selections are not yet connected to arena spawning.

Launch `QuickGame.cmd`, select A FRIDGE TOO FAR, and press F for player controls.
`KitchenMap.cmd` opens the same kitchen directly. H toggles the HUD in either
control mode. G fills the selected actor's meter as a preview helper; Q starts
berserk. Tab changes the controlled actor without moving its HUD panel or state.
P/Esc opens the pause menu and freezes animation, combat, timer and blink phase.
I or Pause/Restart resets health and meters.

Health starts at 100. Runtime health and trailing-fill fields are independent.
Normal Tom/Jerry punches and belly flops now reduce health, advance the original
trailing fill and award berserk meter; see [COMBAT_INTEGRATION.md](COMBAT_INTEGRATION.md).
The lower bar shows meter progress when inactive and the remaining original
900-tick timer when active. The original full-meter blink hides the fill for
phases 0–17 and shows it for 18–35. The active portrait is the original B image;
the original P portrait takes priority over N when health minus trailing health
is below -0.5, with berserk taking priority over both.

## Original source evidence

The target is the verified GTJE5L USA rev 0 DOL, SHA-1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Quick mode writes frontend mode 4.
Its per-player render path calls the health, berserk and portrait functions;
the separate team HUD is a different path.

| Original function/data | Address | Use |
| --- | --- | --- |
| COSD reset | `8005F4D8` | Original shader binding/setup |
| Head image setup | `8005FA34` | Character prefix and costume images |
| Per-player HUD | `8006087C` | Quick Game render dispatch |
| Berserk bar | `80060C4C` | Frame, crop, countdown and ready blink |
| Health bar | `800612E4` | Frame, health and trailing fill |
| Head | `8006160C` | Ring, normal/berserk/pain head and player number |
| Normal layout | `80182E08` | Original normalized positions/padding/spans |
| Portrait reaction threshold | `800F5680` | Double -0.5 |

`tools/trace_battle_hud.py` runs complete original reset, head setup and the
three draw functions under the existing bounded PPC harness. It intercepts
shader lookup, interface draws and platform math/time callbacks. It captures
settled, opaque player panels with normal Tom/Jerry costumes and layout mode 0.
Ready-bar wobble, fade transitions and other HUD/game states are outside this
first implementation. No PPC interpreter runs during native gameplay.

`tools/export_battle_hud.py` writes `GFX/OSD/battle_hud.bin` from these submissions.
The fixed WHD1 export contains 64 templates (4 slots × 2 characters × 8 layers),
five original dynamic constants and size/CRC bindings to OSD.gmf and KITCHEN.gmf.
The native loader validates lengths, references, finite coordinates, color/crop
bounds and container identities before decoding the required original images.
`tools/prepare_pc_assets.py` extracts GFX/OSD and regenerates this export.
These locally extracted game assets remain ignored and are not redistributable
project source.

The maps integration now exports a WHD1 file for every arena, using its own
original OSD container. KITCHEN keeps `battle_hud.bin`; other maps use
`battle_hud_<CONTAINER>.bin`. `export_all_huds()` generates all 13 and the arena
descriptor supplies the container to `load_battle_hud`. Source CRC bindings and
fresh original-template comparisons cover each map; see [MAPS_INTEGRATION.md](MAPS_INTEGRATION.md).

`port/battle_hud.cpp` computes dynamic original bar submissions and alpha-blends
their textures over the scene. The kitchen caches world pixels before the HUD
pass, then paints fresh HUD state onto a copy on each frame. Redraws do not tick
the blink or timer. Camera motion does not change screen-space HUD placement.
The current software nearest sampling and alpha composition are not a verified
match for the original GX rasterization or its filtering.

## Verification

Run after building:

```powershell
$taskConfig=Get-Content tools/local/research-config.json -Raw | ConvertFrom-Json
& $taskConfig.python tools/verify_battle_hud.py --native-exe build/pc/wotw_core.exe --zig $taskConfig.zig
```

The current report is `build/pc/battle-hud-verification.json`. It binds the native
executable, source, exported data and runtime assets, and records:

- 232 original/native draw cases across all four slots, both characters,
  health/trailing health, meter edges, blink boundaries and active timer edges.
  Labels, order, colors and UV crops match exactly; coordinate error is below
  `5e-10` after JSON output rounding.
- 73,728 required texture pixels matching the separate pinned Dolphin decoder,
  plus container metadata matching the game's original loader.
- All 64 installed templates matching fresh original submissions, and rejection
  of malformed CLI input, truncated/trailing data, source CRC mismatch, invalid
  references, nonfinite coordinates, invalid colors and bad UV bounds.
- 23 native integration checks covering the two occupied panels, independent
  actor state, live G/Q berserk, health/trailing fill, pause/reset, blink, camera,
  world-only cache and exact hide/show/redraw restoration.
- The real Quick Game Win32 entry, timer and H route, including autorepeat
  suppression, repeated resizing/repainting and identical restored pixels.

Native captures are `build/research/battle-hud-default.png` and
`build/research/battle-hud-quick-window.png`. Existing locomotion, jump,
belly-flop, punch and berserk verifiers also run on this HUD executable.
Older all-animation reports remain historical and are not promoted to this build.
