# Tom and Jerry: normal ground punches

Both characters now punch in the native kitchen preview. Reopen
`KitchenMap.cmd`, or select A Fridge Too Far through `QuickGame.cmd`, then
press **F** for player control. **Y** punches; release and tap Y again during
the punch to chain the second and third punches. **Tab** selects Tom/Jerry.

This adds the original punch animations, state transitions, combo gate and
recovery timing. Opponent hit detection, damage, knockback and punch audio
remain unimplemented. Normal unarmed mode is covered; berserk, carried-object
variants and airborne Y attacks are separate work.

## Recovered original behavior

The initialized table at `0x8017D03C` binds states 0, 1 and 2 to clips 0, 1 and
2 respectively, with default next state 9 (idle). Idle, walk, run and normal
landing accept input bit 3 to enter state 0. A simultaneous jump (bit 2) has
priority. The punch states have no movement or jump-interrupt rows.

`SetCurrentAttackType` at `0x80036A24` assigns attack types 0, 1 and 2 to these
states; `IsCurrentAttackKicking` at `0x80036A04` returns false for all three.
These are the original punch clips, including Jerry's differently indexed
second/third clips in his animation catalog.

| Character | First punch source frames | Second punch source frames | Third punch source frames |
| --- | ---: | ---: | ---: |
| Tom | 13 | 13 | 18 |
| Jerry | 14 | 16 | 19 |

States 0 and 1 each have a bit-3 transition using predicate 7. The predicate
at `0x80039768..0x800397E4` reads a character-specific start frame from
`0x8017F4D0 + character*10 + predicate_argument`. Both Tom/Jerry entries for
the first two punches are **4**. The normal-mode upper boundary adds **7.0**
from `0x800F3F88`, giving an inclusive source-frame window **4 through 11**.
State 2 has no further punch-chain transition.

A failed timing attempt sets animation flag `0x8000`. The filter block at
`0x80038B68..0x80038BC4` then removes punch input, preventing another attempt
during that animation. `StartNewAnim` clears this bit through its mask at
`0x80035B5C..0x80035B98`. An early press is rejected and locks the current
combo opportunity; it is not buffered to activate on frame four.

The native reproduces this timing/lock behavior for fresh Y presses. Holding
Y does not chain punches or start another chain after recovery. New animations
start at source frame zero, advance by 0.5 per fixed 60 Hz tick, and use the
original `frames - 0.5 - 0.1` end boundary before returning to idle.

## PC integration

Punches preserve the actor's current position/facing. The keyboard preview
locks horizontal steering for the duration of a punch, matching the lack of
locomotion transitions in these states; this is not verification of the full
original motor, momentum or target-facing implementation.

Pause freezes the current punch and rejects new taps. Focus loss and Tab clear
pending input while letting an existing punch finish. The combo lock survives
focus/pause/switching until the next animation begins. I resets actors and all
pending/held/locked punch state. F returns to the animation browser and resets
player action state. Y retains its existing menu behavior outside player
control. Space/second jump, B belly flop and Backspace back remain available.

## Verification

`tools/verify_player_punch.py` executes original PPC code for 224 transition
and lock cases across both characters, four lock-clear cases and 228 clock
cases, including the inclusive timing endpoints and clip-end boundaries.
All compared results match exactly. It also runs 127 native integration checks
and three real Win32 routes: Tom's kitchen, Jerry's kitchen and Quick Game.
The Windows tests perform release/repress Y inputs, complete a three-punch
chain, reject auto-repeat, clear focus input and verify stable buffered redraws.
Twenty malformed command/export arguments are rejected.

```powershell
build/pc/wotw_core.exe --player-punch-test game/assets/files
build/pc/wotw_core.exe --player-punch-window-test game/assets/files build/research/player-punch-window-test.png
build/pc/wotw_core.exe --player-jerry-punch-window-test game/assets/files build/research/player-jerry-punch-window-test.png
build/pc/wotw_core.exe --quick-punch-window-test game/assets/files build/research/quick-punch-window-test.png
```

`--export-player-punch ROOT character,seconds OUTPUT.png` exports a deterministic
native combo: Y at the first tick, then release/repress at ticks 10 and 20.
Character 0 is Tom, 1 is Jerry; time is 0..3 seconds.

The punch report is `build/pc/player-punch-verification.json`, bound to the
native executable, original DOL, relevant source files and assets by hashes.
The full regression runner now requires it and publishes
`native_player_punch` when that complete runner is executed.

The animation verifier also supports a focused original-code comparison:

```powershell
python tools/verify_character_animations.py --native-exe build/pc/wotw_core.exe --clips 0 1 2
```

This checks all original sampled bone matrices and native start/middle/end
skin poses for the six punch clips, while retaining the complete catalog,
browser and malformed-bank checks. Its separate report is
`build/pc/selected-character-animation-verification.json`; it does not replace
the exhaustive 180-clip report. The last project-wide full regression belongs
to the earlier belly-flop build; current punch validation is recorded separately.

Punch milestone build SHA256:
`2706d212b24e843bfefbfd80b01fa5cb078020cee45194ee67643e7c0c4355b0`.
At that milestone the punch, movement, jump, belly-flop and selected-animation
reports all passed and matched that executable, source files and assets. Its
focused record is `build/research/player-punch-summary.json`. For the newer
berserk build and current focused verification, see [PLAYER_BERSERK.md](PLAYER_BERSERK.md).
Movement retains 982 native control checks, normal jumping 216 and belly flop
88. The selected six punch clips passed 7,920 original matrices and 61,578
vertex/time comparisons, with maximum position error 0.00000843. The log is
`build/research/player-punch-clips.log`.

`build/research/tom-jerry-punch.gif` shows both native chains at the same
character scale. It uses 80 native exports in a 40-frame, 20-fps comparison,
with a shared palette. Pixel checks confirm unchanged room background and
headers; see `player-punch-preview-verification.json` and
`player-punch-gif-verification.json` beside the GIF.

Map work is being developed in a separate copy. Integration should retain the
player-control additions in `player_motion.*`, `KitchenIdle`, the kitchen
input/tick/reset code, and the frontend/Win32 routes.
