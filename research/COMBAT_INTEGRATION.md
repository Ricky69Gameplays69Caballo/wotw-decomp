# Two-actor combat and battle pause integration

The native arena adapter now connects the recovered normal Tom/Jerry unarmed
attacks to their original body clips, health, hurt reactions and battle HUD.
This is an increment toward a functioning match. It is still a development
preview with two actors, one keyboard-controlled actor at a time and no CPU AI.

## Playing

Open `QuickGame.cmd`, choose a level, then press F for actor controls. U in the
level picker temporarily makes all thirteen maps available. Stand within reach
of the other actor and face it with WASD. Y punches; fresh timed taps chain the
three punches. Space, release/Space again, then B performs the belly flop.
Tab changes the controlled actor. Q starts berserk when the lower meter is full;
G remains an explicit developer refill. I resets both actors and their combat
fields. P or Esc opens the PC pause menu; arrows/W/S select and Enter confirms.
Resume, Restart and Return to selection are available from Quick Game. Direct
arena windows offer Exit Arena. Backspace also remains the Quick Game shortcut
to level selection. These controls have not been mapped to gamepads yet.

## Recovered behavior now connected

`player_combat.cpp` supplies the original inclusive source-frame contact gates,
animated hand socket transforms, hurt-sphere radii and three-dimensional sphere
contact. The arena samples the current clip's matrices on each fixed 60 Hz tick,
applies the same facing/translation used for drawing, and places the logical
body center one original radius above the render origin. See
[PLAYER_COMBAT.md](PLAYER_COMBAT.md) for source addresses and differential tests.

A successful attack consumes its animation, stores its attack type and awards
8 berserk points through the recovered statistic modifier. Successful 0-to-1
and 1-to-2 follow-ups can bypass ordinary hurt-state invulnerability. An immune
selected opponent consumes the attempt without changing damage, meter or prior
hit type; the original sole-opponent selector can select an actor beyond reach.
Hurt startup remains unconditionally protected where the recovered gates say so.
No distance-only or screen-space overlap substitutes for the hand/body contact.

Normal Tom/Jerry strength and defense are both 50. Base punch damage 3/3/5 and
belly damage 20 become health reductions 2.25/2.25/3.75/15. Berserk first scales
the base by 1.5 and truncates to an integer, as the source does. A berserk target
struck by a normal attacker takes zero damage but still receives reaction 0.
Normal reaction 0 chooses its original side from animated target reference
sockets 7/8; it is not guessed from character facing. Reactions select original
hurt clips 37/38, launched clip 40 and flattened clip 41. The recovered outgoing
hurt-state rule starts the post-hurt timer on animation exit, rather than at
impact. The trailing bar advances by the original 0.1 per tick without snapping;
only the final HUD input is clamped to avoid tiny original undershoots.

Recovered kick composition and 0.94/0.8/0.94 damping move the injured actor.
The third punch launches and landing selects state 24 after its source threshold.
Health-zero requests use the original defeat remap: normal hurt can finish into
state 69/clip 86; fatal flatten/landing uses state 70/clip 87. The last defeat
pose is held as a temporary PC presentation. I or Pause/Restart restores actors.
[PLAYER_DAMAGE.md](PLAYER_DAMAGE.md) describes the arithmetic and original paths.

The pause compositor uses original font/logo resources in an English blue/gold
PC layout. The world cache contains no overlays. Every paint composes fresh HUD
and pause layers, so repeated redraws cannot progressively dim the frame.
Gameplay input, combat clocks, hurt recovery and the trailing bar freeze while
paused; opening clears held/pending actions. Restart resets all combat fields;
Return releases the arena and preserves the chosen level. See
[PAUSE_MENU.md](PAUSE_MENU.md).

## Deliberate limits

The original kick vector is connected to the existing preview gravity and flat
floor guard. Full TEC collision, platforms, obstacles, body/body separation and
precise whole-engine processing order have not been ported. Actor processing
order is currently Tom then Jerry. Selected roster, teams, handicap settings,
four-player targeting, the original gradual target-facing/attack steering,
blocking, held items, other attacks/powerups, CPU and
simultaneous multiplayer remain separate work. Defeat bindings do not constitute
round timers, respawns, scores, winners or results flow. The pause menu is an
adapted PC menu, not a recovered full original pause state machine.

## Verification

After building, use the configured local Python runtime:

```powershell
python tools/verify_player_combat.py --native-exe build/pc/wotw_core.exe
python tools/verify_player_damage.py --native-exe build/pc/wotw_core.exe
python tools/verify_pause_menu.py --native-exe build/pc/wotw_core.exe
python tools/verify_combat_integration.py --native-exe build/pc/wotw_core.exe
```

After the music, HUD, Quick Game, all-arena and Audio menu reports also pass,
`tools/summarize_combat_build.py` verifies their actual build/source/asset hashes
and writes `build/research/combat-pause-music-summary.json`.

The first two suites compare recovered helpers against original PPC execution.
The integration suite tests live native actors: Y input/contact, misses and height
separation, one-hit consumption, combo immunity bypass, damage/meter, all current
hurt paths, launch/landing, defeat, post-hurt timing, pause/reset and 60/120/240
update partitions. It also checks the existing movement/jump/air-action/punch/rage
regressions, real Win32 pause timers/Esc/restart/exit, deterministic overlay redraws
and all thirteen Quick Game pause Restart/Return paths. Reports bind the actual
executable/source/assets; old exhaustive animation reports remain historical
when their executable hash differs. No claim of a complete matching game rebuild
or complete battle follows from this subset.
