# Normal player damage and reactions

This increment recovers the normal Tom/Jerry damage arithmetic, health-bar
trailing value, hit reactions, short invulnerability clock, reaction kick
composition/damping, and the health-zero animation remap. It does not supply
map collision, complete knockdown/landing physics, weapon/powerup effects,
team elimination, respawning, or match results.

The source is the local GTJE5L USA revision-0 DOL, SHA1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. The candidate is
`port/player_damage.h/.cpp`. `tools/research_player_damage.py` records original
data and isolated original dispatch outcomes in
`build/research/player-damage-original.json`.

## Health and arithmetic

`CPlayerStats` is at `player+0x87BC`. The actual health is stats `+0x24`, and
the HUD trailing value is `+0x2C`. Both are initialized to 100.0 by
`0x800470F8/0x80047100`, using the float at `0x800F4930`.

`ModifyDamageAmountByCharacterStrength` at `0x8004746C` reads the attacker's
runtime strength byte at `player+0xB2D7`. Individual single-precision operations
are retained:

```
modified = amount * strength
modified /= 100
modified -= amount * 0.5
amount += modified
```

`DamagePlayer` at `0x80047590` reads the target defense byte at `+0xB2D8`.
Its normal branch at `0x80047760` performs:

```
reduction = defense * 0.5
reduction = amount * reduction
reduction /= 100
amount -= reduction
if health > amount:
    health -= amount
else:
    health = 0
    # begin knockout processing
```

The normal valid statistic range is 0..100. Native event validation rejects
non-finite or invalid health/damage inputs; collision/invulnerability, match,
alive, respawn and special-state gates belong to the caller. The original
entry rejects damage when either global match gate `+0x3D8D0/+0x3D8D4` is set,
the player alive field `+0xB38C` is zero, the signed respawn field `+0xB90A` is
not -1, or `+0xB36C` is 1. The verifier executes all five original early-return
paths; its native `enabled` event gate represents the caller's combined check.

The initialization in `src/Game/PLYR_Main.cpp` copies the character record at
`0x8017D468 + character*0xD8` into runtime statistics. Strength is byte 3 and
defense byte 4; both are 50 for normal Tom and Jerry. Handicap settings can
modify these bytes. At those default statistics, the first two unarmed punch
types deal 2.25 health each, the third 3.75, and the belly flop 15, before any
other game modes or powerups.

The separate original unarmed contact table has base damage `3,3,5,20` and
reaction IDs `0,0,2,7` for attack types 0..3. The attacker berserk multiplier
is 1.5, followed by truncation to `u16` before strength modification
(`0x800371F0..0x80037210`): 3 becomes 4; 5 becomes 7; 20 becomes 30. Contact
awards the attacker 8 berserk points through the existing scoring function at
`0x800374AC..0x800374C0`; this is not the health lost by the target.

If the target is berserk and the attacker is not, the original branch at
`0x800370D0..0x80037118` overrides damage to zero and reaction ID to 0 (except
the existing no-reaction ID 10 branch). Contact processing continues and can
produce a normal small hit reaction and the attacker point award. It is not
a general suppression of hit reactions.

The original health trailing value changes by **0.1 per 60 Hz update**, toward
actual health (`0x80047270..0x800472A4`, constant `0x800F4948`). It does not
snap at the target: fractional differences can oscillate across it by one
step. The HUD independently bounds displayed fill/crop values.

## Reaction animation and force

The reaction records are 28-byte entries at `0x8017E3E0`: force vector,
secondary vector, and external interaction bit. They are consumed by
`ProcessExternalInteractions` at `0x80038EBC`, using the six-byte external
table at `0x8017CC40`. Normal reactions are ignored when current animation
state flags (`0x8017D03C + state*14`) have bit `0x40`.

| Attack reaction | External bit | Animation state | Clip | Original default next |
|---|---:|---:|---:|---:|
| 0, reference-distance option 0 | 0 | 20 | 37 | 9 |
| 0, reference-distance option 1 | 1 | 21 | 38 | 9 |
| 1 or 2 | 5 | 23 | 40 | 23 |
| 7, belly flop | 14 | 24 | 41 | 9 |

Reaction 0's choice is established by comparing the attacking hand's distances
to the target's reference sockets 7 and 8. Bit 1 is selected if distance to
socket 7 is greater than or equal to distance to socket 8; bit 0 otherwise
(`0x80036E10..0x80036E8C`, `0x8003726C..0x80037298`). Calling this a front/back
facing test would be inaccurate. The combat helper supplies the reference
socket calculation.

The first two punches have zero reaction kick vector. Reaction 2 has raw force
`(1.1,6.5,1.1)` and reaction 7 has zero force. Reaction 1 has
`(0.4,2.4,0.4)`, but normal third punches select reaction 2.

The normal direction starts at target logical center (`target+0xB300`) minus
attacker position (`attacker animation+0x89C`), including all three dimensions
(`0x80036BF4..0x80036C48`). The original normalizes this vector and multiplies
its components by 3 at `0x80036E90..0x80036EC0`. Then the normal reaction path
at `0x80037404..0x80037450` multiplies X and Z by the raw record's force X/Z,
and assigns force Y directly. `player_damage_force` preserves the two distinct
horizontal float multiplications. `PlayerDamageReaction.force_x/z` remain
nominal combined scales for inspection, not an exact replacement for this
operation order.

Movement adds the stored kick vector (`+0xB2DC/+0xB2E0/+0xB2E4`) to displacement
at `0x80039FB0..0x80039FFC`. After movement, normal per-tick damping at
`0x80041E8C..0x80041EF4` multiplies X/Z by 0.94 and Y by 0.8. These floats are
at `0x800F4668/0x800F466C`. `player_damage_force_step` ports this arithmetic.
Gravity, ground contact, movement collision and hit landing remain separate
systems; using this kick with the preview floor guard is an adapted integration.

The source grants 0.4 seconds of hit invulnerability when **leaving** states
20/21, and 1.0 second when leaving other qualifying states
(`0x80035510..0x80035570`); the grant requires the outgoing state's original
animation flag `0x400` or owner flag `0x20`. Incoming state is held separately
in r29, and is not installed in `animation+0x7E04` until `0x80035B68`. Thus
the timer must be granted on exit from the reaction, rather than on impact;
the reaction's state flag already protects during the reaction. At 60 Hz,
`0x8003B1C0..0x8003B218` subtracts `1.0/60.0` while the value is positive,
without clamping the final small negative overshoot. Contact invulnerability
also depends on state flags and combo bypass rules owned by the combat helper.

## Health zero

The original lethal branch stores health zero, sets owner flag `0x8000`,
sets the alive field to zero and initializes a 5*60 tick knockout timer at
`+0xB390` (`0x800477F0..0x8004782C`). It subsequently updates team membership,
winner/tie status, commentary and round state. Those systems are not implied
by the arithmetic helper.

`StartNewAnim` at `0x800359EC..0x80035A90` applies this health-zero remap:

- Requested state 24 becomes state 70, clip 87.
- States 20..23, 25..27, 46, 48, 50, 53, 59 and 61 pass through.
- Every other request becomes state 69, clip 86.

Thus a lethal normal punch can play clip 37/38 and then its requested idle
state 9 becomes defeat state 69. A lethal belly reaction becomes state 70.
The helper ports this remap. Holding the final defeat pose in the preview is
an explicit interim presentation choice until full original lifecycle and
results processing are integrated.

## Verification

```
python tools/verify_player_damage.py --native-exe build/pc/wotw_core.exe
```

The integrated native core must route `--player-damage-case` to
`player_damage_case`. The command accepts:

```
HEALTH DISPLAY DAMAGE DEFENSE BASE STRENGTH CURRENT REACTION SIDE ENABLED STEPS INVUL [DIRECTION_X DIRECTION_Z]
```

An isolated actual-source check is also available with `--zig PATH_TO_ZIG`.
It compiles `port/player_damage.cpp` with a tiny driver under
`build/research/player-damage-helper`, and does not replace the game executable.
The report explicitly distinguishes this from an integrated native build.

The focused suite verifies 49 original strength cases, 180 defense/health/KO
branches, five original rejection gates, 35 trailing health cases, 380 original
external reaction dispatch cases, 270 successful clip/return bindings, all 76
state clip/next bindings, all 76 original knockout remaps, 36 invulnerability
clock cases, six outgoing-state timer grant cases, 150 force composition/damping trajectories, and malformed input
rejection. The external dispatcher runs with only rotation, carried-object,
shock/effect, audio and pancake output calls bypassed. The report records
source hashes and the tested executable hash; a standalone helper pass is not
evidence that the native actor integration or a complete fight has passed.
