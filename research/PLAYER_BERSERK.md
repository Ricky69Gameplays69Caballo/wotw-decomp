# Tom and Jerry berserk preview

Open `KitchenMap.cmd`, press **F** for player controls, **G** to fill the meter,
then **Q** to activate berserk. **Tab** switches Tom/Jerry. The title shows the
selected character's meter or remaining time. Startup plays once, then movement,
jumping, belly flops and Y punch chains remain available. P pauses the simulation;
I resets both actors and meters. F returns to the animation browser.

**G is a preview refill**, added because real hits/damage do not award meter yet.
It cannot extend an active timer. Q needs a fresh press with a full meter on an
eligible ground state. Startup rejects movement, jump and punch interruption.
Focus loss and Tab clear pending input while existing timers continue; P freezes
both actors and cancels pending activation. Browser/reset clear the entire mode.

## Original evidence

All addresses refer to USA GTJE5L rev 0, DOL SHA1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

- Meter `CPlayerStats + 0x18` (owner `+0x87D4`), active flag `+0x1C`
  (`+0x87D8`), unsigned 16-bit timer `+0x20` (`+0x87DC`).
- Input filter `800388EC..80038958` allows input bit 15 only at meter >= 100
  and while inactive. Constructor-initialized table `8017D03C` maps bit 15 to
  state 40 with predicate 5 from states 7, 8, 9, 10, 15 and 75. The current
  limited control adapter does not otherwise enter states 10 or 75.
- Predicate 5 at `8003972C` calls `StartBerserk` and drops any carried object.
  State 40 uses clip **57**, then defaults to state 9 / idle clip 12. Tom's
  original clip has **44 source frames**; Jerry's has **49**. Source playback
  advances 0.5 frame per NTSC tick, with the original end boundary.
- `StartBerserk` `80046E70` sets active=1, clears a powerup/charred textures,
  initializes timer to **15 * 60 = 900 ticks**, and submits SFX effect 12.
- Stats update `800472A4..800472E0` tests zero **before** decrement. A timer
  of 1 becomes 0 while still active; the next update calls `EndBerserk`
  `80046D38`, clears active/timer and normally empties the meter. Preview
  simulation runs these updates before processing new input, matching the
  stats-before-animation activation order.
- `ScoreBerserkPoints` `80046FC4` adds
  `points + ((points * stat / 100) - points * 0.5)`, capped at 100, only
  while inactive. The native helper preserves single-precision operation order.
  Differential scoring currently covers normal unarmed mode (`owner+B3EC=0`).
- Effect 12 `8004FC18` sets SFX slot `+0x78+player` to **0x3A (58)**.
  Effect processing `8005579C` decrements it; zero starts red lighting.
  `800F4FA8` holds color `(1,0,0)`; `800F4FB4` direction `(0,-1,0)`.
  The original multiplies level ambient by red and adds a red directional
  light in slot 1 while keeping the level directional light in slot 0
  (`SetPlayerLighting` `8003E448`).

The native renderer approximates that light setup using its existing ambient
and diffuse weights. It preserves the normal directional shading and changes
the selected actor only. Full GX lighting/material parity, startup/end particles,
facial-expression control and audio are not implemented. The delayed light uses
58 fixed preview updates after activation; ordering against the complete original
SFX scheduler is not yet verified.

The separate `owner+B3EC` byte is **not** the berserk flag. The alternate punch
window at `80039784` depends on that mode, so normal unarmed berserk retains the
existing frame-4-through-11 punch windows. There is no invented size/speed boost
or alternate body bank attached to berserk here. The original damage path checks
the real berserk flag and uses other damage/reaction values, but target detection,
damage, knockback and actual combat scoring still need their consumers ported.

## Verification and artifacts

```powershell
python tools/research_player_berserk.py
python tools/verify_player_berserk.py --native-exe build/pc/wotw_core.exe
python tools/verify_character_animations.py --native-exe build/pc/wotw_core.exe --clips 57
```

`build/pc/player-berserk-verification.json` records 608 original activation
gate/transition cases, 240 scoring cases, 42 timer/expiry cases, 20 effect-delay
cases, 192 source clocks, 56 native integration checks and three real Win32
routes (Tom, Jerry, Quick Game). The harness executes full original transition,
start/end and score bodies; platform side effects are explicitly bypassed.
Native controls exercise startup lock, original priority, timer expiry during
an attack, pause/focus/switch/reset and equal 60/120 Hz simulation results.

The focused animation report checks the two clip-57 exports against all 8,096
original sampled bone matrices and 20,526 native vertex/time comparisons.
It also retains the complete 180-clip browser/control and malformed-bank checks.
`--clips 57` writes `selected-character-animation-verification.json`; it does
not replace the historical exhaustive 180-clip report. The project-wide full
baseline belongs to an older build and is not current berserk validation.

`tools/render_player_berserk_preview.py` creates an 80-native-export, two-column
startup comparison at identical scale, with a stable GIF palette. Current
focused build/report bindings are recorded in
`build/research/player-berserk-summary.json` after successful final validation.

Accepted focused build SHA256:
`6aab340a9e3cd96db7621714098359a0b70ca717b2173632f582ac107452a7dc`.
All five current player reports, both selected original activation clips and the
80-export preview match this executable. The encoded GIF also passes stationary
room/header pixel checks with its shared palette.

Map additions remain in a separate workspace; retain `PlayerBerserk`, input/tick,
skin-lighting/reset changes and Win32/frontend routing when integrating maps.
