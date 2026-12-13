# Tom and Jerry: keyboard locomotion

Implemented 2026-10-14. The kitchen preview now supports held-key movement,
camera-relative facing, and automatic selection of the original normal unarmed
idle, walk and run animations. Tom and Jerry retain the verified original mesh
sizes. Their placements are still independent of the Quick Game roster.

Open `KitchenMap.cmd`, or `QuickGame.cmd` -> Space -> A FRIDGE TOO FAR -> Enter.
Press **F** inside the kitchen to enter player control. The initial mode remains
the animation browser so the complete body-clip catalog stays accessible.

| Key in player control | Action |
| --- | --- |
| W / A / S / D, held | Run in the corresponding direction on screen |
| Shift, held with movement | Walk |
| Tab | Switch between Tom and Jerry; clears held input |
| Space | Jump once per press |
| P | Pause / resume movement and animation |
| I | Reset both actors to their initial positions, facing and idle |
| Arrows / +/- / R | Orbit / zoom / reset the camera |
| F | Return to the animation browser |
| B / Backspace | Return to arena selection through Quick Game |
| Esc | Close |

Focus loss clears held input. Opposite keys cancel, diagonal input is normalized,
and camera reset preserves player positions and animation phase. Returning to
the browser stops movement, restores idle, and enables J/K for Tom and N/M for
Jerry. In the browser WASD pans the camera; I restarts both default idle clips.
Space still pauses in the browser. Normal unarmed jumps now use original
thrust/gravity and jump/fall/landing bindings; see [PLAYER_JUMP.md](PLAYER_JUMP.md).

## Recovered original behavior

The normal movement records are in the original fourteen-byte state table at
`0x8017D03C`. Its transition offsets are initially zero in the DOL; the original
initialization loop at `0x8003650C..0x80036548` fills them using prefix sums.
Reading the raw, uninitialized offsets gives the wrong transition rows.

| State | Behavior | Original clip ID | Input bit |
| ---: | --- | ---: | ---: |
| 9 | Normal idle | 12 | 21 |
| 8 | Normal walk | 9 | 22 |
| 7 | Normal run | 7 | 23 |

The six-byte transition rows begin at `0x8017F53E`. Normal movement states use
predicate zero for these inputs. `ProcessInputToGetNewAnim` at `0x800394BC`
scans input bits in ascending order, skipping a transition to the current state
when that row is absent. All three states and every combination of the three
motion bits are checked by executing the original routine.

The original player-stat table at `0x8017D468` uses `0xD8`-byte entries. Tom's
first byte is 50 and Jerry's is 90. The dry-frame horizontal speed cap arithmetic
at `0x800419F4..0x80041A3C` is:

```
limit = stat / 200.0f - 0.25f + 1.0f
```

This gives Tom 1.0 and Jerry approximately 1.2 world units per 60 Hz tick.
Keyboard running applies those caps directly: 60 and 72 units per second.
Shift walking uses half input strength. Immediate velocity assignment is a
preview adaptation; the original acceleration and braking have not been ported.

At 60 Hz the original animation advance is `30/60 = 0.5` source frames per tick.
States 8 and 9 use this advance directly. State 7 multiplies it by
`sqrt(input_strength)` before adding it to the counter. The original loop
boundary resets to zero at `source_frames - 0.5 - 0.1`. Entering a movement state
starts its clip at frame zero. Keyboard run strength is one; walk has its own
state and uses the fixed 0.5 clock. The original bounded clock path executes
`0x8003A2AC` through `0x8003A39C` or `0x8003A488`, including the original square
root routine for running.

Native simulation uses a 60 Hz accumulator independently of render cadence.
Catch-up after a long stall is capped at 0.25 seconds. Facing uses the verified
original unscaled basis: column zero `(fz,0,-fx)`, column one up, column two
`(fx,0,fz)`. Positions/facing changes invalidate the skinned geometry even when
the body remains on the same animation sample.

## Rendered-floor guard

The original kitchen export's mesh 236 contains 427 flat fighting-floor triangles
at Y=0. Movement checks their union, excluding degenerate triangles. A footprint
uses the original mesh's lowest vertices within 0.75 world units of the initial
sole, giving radii of about 5.59 for Tom and 2.66 for Jerry. Each candidate checks
the center and eight perimeter points. Movement is subdivided into steps no
larger than half a world unit; blocked diagonals can slide along either axis.

This conservative guard keeps the preview on the visible fighting floor. It is
not the game's TEC collision system. The second jump and belly-flop motion are
now available; see [PLAYER_BELLY.md](PLAYER_BELLY.md). Countertop movement,
player/prop collision, ring-outs, damage/combat, AI, controllers/analog input, carried
props, hazards, audio and facial morphs remain unfinished.

The original TEC parser has separately been audited against all 200 kitchen
collision triangles; see [KITCHEN_COLLISION.md](KITCHEN_COLLISION.md).

## Verification

`tools/verify_player_motion.py` compares 24 original input transitions, all 256
speed-stat caps and 1,602 original clock cases, including multiple complete
loops, boundary values and seeded strengths. Keyboard clocks agree exactly in
the stateful tests; fractional-strength probes differ by at most about
0.000000477 source frames.

The native controls test covers 982 trajectory/input/floor checks, including
60/120 Hz equivalence, pause, cancellation, switching, focus loss, facing, stall
catch-up, and long held input at each edge for both actors. Separate real Win32
tests dispatch held keys in the direct kitchen and through Quick Game, exercise
WM_TIMER, release/focus loss, ignore repeated toggle keys and verify stable
buffered redraws and graphics resources. Quick Game also checks movement and
clearing held input when returning to the level menu.

Reports bind to the native executable, original DOL, implementation/verifier
sources and map/character assets. The regression runner includes this suite;
`build/pc/player-motion-verification.json` supplies `native_player_motion` in
`build/research/summary.json`.

```powershell
build/pc/wotw_core.exe --player-controls-test game/assets/files
build/pc/wotw_core.exe --player-controls-window-test game/assets/files build/research/player-controls-window.png
build/pc/wotw_core.exe --quick-player-window-test game/assets/files build/research/player-controls-quick-window.png
```

`--export-player-controls ROOT character,seconds OUTPUT.png` produces a
deterministic native room frame: the selected actor holds right for 0.8 seconds,
then releases into idle. Character is 0 for Tom or 1 for Jerry; time is 0..3
seconds. Both use the same camera and original sizes.

`build/research/tom-jerry-player-motion.gif` shows native running and release into
idle for both actors, using that deterministic path and a shared camera.

The full regression passed on 2026-10-14 using the verified existing extracted
assets. Native executable SHA-256:
`bd187b5c0f422fa2018461e1a130014fbab53c0b9f9237a49f5d06826bdf18df`.
`build/research/player-motion-full-run.log` records the complete run, and
`build/research/player-motion-all-clips.log` records the independent fresh
all-clip comparison. All 180 clips, 355,872 original matrices and 1,845,606
vertex/time comparisons passed again, alongside the original character-size
audit, menu/asset suites and both held-key movement windows. The original
locomotion comparisons and 982 native checks passed on this executable. That run
used locally extracted assets while DolphinTool was blocked by Application
Control. The user subsequently cleared the Windows policy block; the corrected
jump build and extraction-tool help now run. See [PLAYER_JUMP.md](PLAYER_JUMP.md)
for the current build and verification status.

The jump build subsequently passed the full regression on the same local date,
SHA-256 `c6464c16072caf33b95a3d0074faf367748c644d9bac6d72e79f421ac3822fe6`.
All locomotion comparisons and 982 native checks pass on that build too, along
with the new jump suite and fresh verification of all 180 body clips. See
`build/research/player-jump-full-run.log` and [PLAYER_JUMP.md](PLAYER_JUMP.md).
