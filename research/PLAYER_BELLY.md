# Tom and Jerry: second jump and belly flop

Implemented 2026-10-14 in the native kitchen preview for both characters.
Reopen `KitchenMap.cmd`, or enter A Fridge Too Far through `QuickGame.cmd`.
Press **F** to enable player control, then **Space**, release and press
**Space** again while airborne, then press **B**. **Tab** selects Tom/Jerry.
**Backspace** returns to level selection; B retains its Back function in
menus and the animation browser.

This implements the movement/animation part of the attack: second-jump thrust,
attack descent, floor contact and recovery. Damage, target hit detection and
knockback are not implemented. The existing floor adapter still provides
flat Y=0 contact, rather than the complete original TEC collision solver.

## Original state/animation evidence

The initialized fourteen-byte table at `0x8017D03C` and six-byte input rows
at `0x8017F53E` establish these bindings for GTJE5L rev 0, DOL SHA1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`:

| State | Original clip | Default next | Relevant input |
| ---: | ---: | ---: | --- |
| 12: first jump | 20 | 14 | Forced bit 34 enters 13 |
| 13: second jump | 23 | 14 | Action bit 4 enters 29; contact bit 25 enters 15 |
| 14: fall | 25 | 14 | Table accepts forced bit 34; contact enters 15 |
| 29: belly flop | 46 | 14 | Contact bit 25 enters 71 |
| 71: attack recovery | 88 | 9 | No jump/attack input rows |

`FilterInvalidInputs` at `0x80038454..0x80038498` latches animation flag
`0x10000` for a jump input in state 12, except carried variant 2.
`PLYR_AddInForcedInputs` at `0x8003DFD0..0x8003E00C` converts that latch to
bit 34 when the **previous** thrust-counter byte is greater than nine, then
clears the latch. An early second press therefore waits for that gate.
The native allows one queued second jump in state 12 and no third jump.
It does not offer a new jump during fall solely because the table accepts bit
34: the observed latch setter is specific to state 12.

The state-13 info block at `0x8003AFFC..0x8003B048` sets flag `0x80` when
the integer source frame is at most `source_frames - 5`. The native maps
a fresh keyboard B press during this window to action bit 4. This is a PC
input adaptation; the full original controller filtering pipeline has not
been ported.

| Character | Second jump source frames | Last eligible B frame | Attack frames | Recovery frames |
| --- | ---: | ---: | ---: | ---: |
| Tom | 12 | 7.5 | 30 | 10 |
| Jerry | 20 | 15.5 | 10 | 12 |

Tom uses the original belly-first pose; Jerry uses his original seated stomp.
Every pose comes from the existing exported skeletal banks. No replacement
pose or rescaling is introduced.

## Physics and PC integration

`CPlayer::Process` uses the existing `0.75f` vertical-motor damping.
State 13 adds `0.52f` for its first nine thrust-counter ticks, capped at
`3.65f`; state 12 retains `0.57f`. The original new-animation resets clear
the motor and byte counter when entering the second jump or attack while
preserving current world height. Gravity remains separate from the motor.

`DetermineGravity` at `0x800431A0` suppresses gravity while the motor exceeds
`0.1f`. Otherwise, state 29 multiplies its existing gravity Y by `0.5f`
through source frame 2 inclusive, then by `1.4f` after frame 2, before
`UpdateGravityVector` adds `-0.3f` and clamps descent to `-5.0f` at 60 Hz.

The preview advances physics at a fixed 60 Hz, adds motor plus gravity to
height and selects state 71 on floor contact from state 29. The complete
recovery clip plays before returning to idle. B and Space need fresh presses;
held keys do not repeat an attack or automatically jump after landing.
Airborne normal movement retains the recovered 0.7 horizontal multiplier.
The current keyboard adapter locks horizontal steering during the attack
and recovery; full original momentum is outside this implementation.

Pause, focus loss and switching characters clear pending combo inputs.
Existing flight can finish after focus loss or Tab; F and I reset flight.
Quick Game consumes B as the attack in player-control mode. Backspace leaves
the arena, and B remains Back in menus/browser mode.

## Verification

`tools/verify_player_belly.py` executes the original PPC code for:

- 44 state-table input transitions and 24 early-input latch cases.
- 108 second-jump gate/latch-consumption cases.
- 340 attack-window and clip/default-state cases across both characters.
- 552 vertical arithmetic cases, including byte wrap, frame 2, gravity
  suppression, terminal speed, seeded values and stateful sequences.

All scalar physics comparisons match exactly as float32. The separate
normal-jump and locomotion suites continue to test their existing paths.
The belly suite also runs 88 native integration checks and three real Win32
routes: Tom, Jerry and Quick Game, including the release/repress combo,
held-key rejection, landing recovery, focus clearing and stable redraws.
It rejects 24 malformed argument cases.

The report is `build/pc/player-belly-verification.json`; it binds the build,
original DOL, verifier/native sources and relevant assets by hashes. The full
runner requires this report and publishes `native_player_belly` in
`build/research/summary.json`.

```powershell
build/pc/wotw_core.exe --player-belly-test game/assets/files
build/pc/wotw_core.exe --player-belly-window-test game/assets/files build/research/player-belly-window-test.png
build/pc/wotw_core.exe --player-jerry-belly-window-test game/assets/files build/research/player-jerry-belly-window-test.png
build/pc/wotw_core.exe --quick-belly-window-test game/assets/files build/research/quick-belly-window-test.png
```

`--export-player-belly ROOT character,seconds OUTPUT.png` exports a deterministic
native combo frame at 60 Hz; character 0 is Tom, 1 is Jerry, and time is 0..3
seconds. It presses Space initially, releases/represses at tick 6 and presses B
at tick 18. These exports are preview evidence, not an original collision or
combat oracle.

The tested native build is SHA256
`df600c6b19cecde2eea4b30c1a75c0b8c5b82f3c3b8699aa4fc5abab82da14d1`.
Its focused belly, normal-jump and movement reports all passed with current
source/asset bindings. The normal-jump suite retains 216 integration checks
and 223 exact arithmetic cases; movement retains 982 control checks.

`build/research/tom-jerry-belly-flop.gif` shows both native combos at the same
scale, using 80 native exports in a 40-frame, 20-fps comparison. The fixed
palette preserves background colors. Separate pixel checks confirm that the
native environment outside the actor region, and the GIF background/headers,
remain unchanged. Evidence is in `player-belly-preview-verification.json`
and `player-belly-gif-verification.json` in the same directory.

The complete regression passed for this same executable, including
`native_player_belly` in `build/research/summary.json`. Logs are
`build/research/player-belly-full-run.log` and
`build/research/player-belly-all-clips.log`. The independent animation sweep
passed all 180 clips, 355,872 original bone matrices and 1,845,606 vertex/time
comparisons, with maximum position error 0.00001018. The original character
size ratio remains 1.840918. No native source or assets changed after these
checks; subsequent edits only recorded the result in documentation.

## Remaining hit/damage path

Assembly inspection located the following next integration points. These are
research findings, not additional implemented or differentially verified
combat behavior:

- `SetCurrentAttackType` at `0x80036A24` assigns type 3 to state 29.
- `DoesAttackConnect` at `0x80036B48` depends on a selected target, target
  invulnerability and existing attack flags. For states 28/29 its center comes
  from the attacker's position, and the initial distance check uses attacker
  runtime radius `player+0xAFD0`, plus 3.0 from `0x800F3ED8`, plus target radius.
  These runtime radii are not the preview's foot-guard radii.
- The unarmed damage bytes at `0x8017DDC0` are `3,3,5,20,0,0`; type 3 selects
  20. The unarmed reaction bytes at `0x8017DDB0` select reaction 7 for type 3.
  Held weapons, berserk and other conditions change this path.
- The routine calls `ModifyDamageAmountByCharacterStrength` at `0x8004746C`
  and then the target's `DamagePlayer` at `0x80047590`. The strength modifier
  reads runtime `player+0xB2D7`, using constants 100.0 and 0.5 at
  `0x800F4968/0x800F496C`; its arithmetic is
  `amount + ((amount * strength / 100) - amount * 0.5)` with individual float
  operations. This does not establish starting health or the full damage rules.
- Target reaction flags, force vectors, berserk points, sounds and attack
  reuse timers are also updated by `DoesAttackConnect`. Merely subtracting a
  guessed health value on floor contact would omit those behaviors and the
  original contact timing.

Recover target selection, original body radii and active-attack scheduling,
then connect the damage/reaction consumer before claiming a damaging attack.
