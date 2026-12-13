# Original Tom/Jerry contact helpers

`port/player_combat.cpp` recovers the normal unarmed contact gates, socket
positions and sphere tests for the current Tom/Jerry actors. The helper's
original-code checks are separate from the arena tick adapter and from damage,
reactions and health in `port/player_damage.cpp`.

The verified binary is GTJE5L revision 0, DOL SHA1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Contact timing and one successful hit per animation

The original scheduler at `0x8003AC60..0x8003AD04` reads each state's byte 11
from the records at `0x8017D03C`. This indexes character-specific first/last
contact-frame tables at `0x8017CDC8` and `0x8017CE99`, with a 19-byte character
stride. Both endpoints are inclusive, and the compared source frame is the
truncated unsigned halfword at animation offset `0x1C40`.

| Action/state | Tom contact source frames | Jerry contact source frames | Socket side |
| --- | --- | --- | --- |
| First punch/0 | 3 through 7 | 1 through 7 | 2 |
| Second punch/1 | 3 through 7 | 4 through 9 | 1 |
| Third punch/2 | 3 through 13 | 3 through 9 | 2 |
| Air attack/28 | 2 through 10 | 1 through 30 | 2 |
| Belly flop/29 | 2 through 29 | 1 through 30 | 4 |

These contact windows differ from the frame-4-through-11 fresh-input combo
gate. For example, Tom's first punch still permits contact at source frame
7.5 because the original compares the truncated frame 7.

Player flag `owner+0xB3E0` bit `0x800` disables contact processing. Animation
flag `0x20` inhibits another successful contact during that animation; it is
set only after `DoesAttackConnect` returns true. A miss can be checked again
later within the same contact window.

An invulnerable selected target is a special consumed attempt: the complete
original routine returns true without damage, meter awards or updating the
previous-hit type, even when the target lies outside the contact sphere.
This is established by `0x800375B8..0x800375C4` and full original calls with
near and far targets. It must not remain retryable until invulnerability ends.

The previous successful attack type is stored on the attacker at animation
offset `0x92B`. `StartNewAnim` at `0x800354E8..0x80035510` clears combo blocker
`0x200` and preserves the previous type when the outgoing animation hit. An
outgoing animation without a hit sets blocker `0x200` and resets the previous
type to 111. This rule applies to every animation change, including idle.
The portable `player_attack_restart` implements this step; the caller then
clears its separate consumed flag.

When blocker `0x200` is clear, successful attack type 0 followed by type 1,
or type 1 followed by type 2, bypasses the ordinary target reaction-state and
invulnerability-timer checks. Explicit target states 40, 54, 66 and 67 remain
invulnerable. Normal state flag `0x400` and a positive animation `0x7DE8`
timer otherwise inhibit a hit (`0x8003C0AC..0x8003C164`).

## Original attack spheres and animated sockets

`CPlyrCollision::Initialise` at `0x8003C3E0` writes the body radius from the
character record's float at offset `0x10`, into `owner+0xAFD0`:

| Character | Original body sphere radius | Normal punch sphere radius | Belly sphere radius |
| --- | ---: | ---: | ---: |
| Tom | 7.199999809265137 | 7 | 10.199999809265137 |
| Jerry | 4.300000190734863 | 7 | 7.300000190734863 |

The normal punch radius comes from `0x800F3EE0`. Belly states 28/29 use the
attacker's body center and body radius plus 3 from `0x800F3ED8`.
`DoesAttackConnect` at `0x80036D34..0x80036DB4` checks a full three-dimensional
distance, including Y, against the sum of attack and target radii.

The body center (`owner+0xB300`) is the render/foot origin
(`owner+0xB2F4`) plus the body radius on Y. The original reset block at
`0x8003F8A8` and respawn block around `0x80040B24` establish this relationship.
The arena's existing foot origin is `y=-ground+height`; its body center adds
the original radius, while retaining the preview's current grounding.

For punches, `DetermineFinalSkeletonMatrices` at `0x80037E3C..0x80037ED0`
builds ten world sockets. State record byte 10 chooses the attacking socket.
The character socket-to-joint table is `0x8017D530 + character*0xD8`.
For both Tom and Jerry, side 1 uses joint 25 and side 2 uses joint 16.
`CHR_ReturnSkinnedJointPosition` at `0x800B0AB8` retrieves the bind vector from
the loaded GCD skeleton's joint record at `joint*56+4`. The original applies
the animated skin matrix to that bind vector, then applies the actor's world
matrix. The bind values in the portable helper are recovered from the verified
local GCDs, not inferred from visual bounds or the preview's foot-guard radius.

`player_attack_socket` performs the original multiply/FMA order for the local
socket. It requires an affine matrix, as the validated `.wcb` clip loader does.
The caller applies its existing facing and translation afterward.

Reaction 0's automatic external flag 0/1 is selected by comparing the attack
socket's distances to the target's original socket 7 and socket 8, with equality
selecting flag 1 (`0x80036DE8..0x80036E88`, `0x8003726C..0x8003727C`).
These references are character-specific: Tom joints 6/1, Jerry joints 9/11.
The helper exposes their bind vectors and transforms through
`player_reaction_reference`, `player_reaction_socket` and
`player_reaction_side`. They are not replaced with an assumed facing test.

## Damage metadata for its separate consumer

Original unarmed attack types 0, 1, 2 and 3 use base damage 3, 3, 5 and 20
(`0x8017DDC0`), and reaction IDs 0, 0, 2 and 7. The corresponding normal and
berserk reaction tables at `0x8017DDB0` and `0x8017DDB8` have the same four
values. An attacking berserk actor multiplies the float base by 1.5, and the
original truncates it to unsigned 16-bit before applying character strength;
thus base 3 becomes 4, not 4.5, and base 5 becomes 7, not 7.5. A successful
contact awards the attacker 8 berserk points at `0x800374AC..0x800374C0`, then
the already recovered berserk statistic modifier applies.

The target's berserk, held-object, powerup, blocking and special-mode branches
also change damage and reactions. The geometry helper deliberately does not
subtract health or duplicate the damage helper's arithmetic.

## Verification and integration limits

Run the current game executable's helper comparisons with:

```powershell
python tools/verify_player_combat.py --native-exe build/pc/wotw_core.exe
```

The verifier executes bounded original PPC blocks for the contact frame gates,
inhibiting flags, ordinary invulnerability, combo bypass and new-animation
previous-hit reset; it also executes the original 3D contact distance and socket
transforms. It verifies exact bind/matrix results, boundary sphere contacts and
malformed CLI arguments. The report binds the executable, helper sources and
original GCD hashes. `--probe-exe` instead checks an isolated helper binary and
writes a separate report; it does not establish game integration.

The current two-actor arena adapter chooses the sole other actor as the target
and uses the pose visible at its fixed tick. Full original normal target-selector
calls at `0x8004417C` verify that a sole eligible unarmed ground-level opponent
is selected even far away, behind or to the side. Four-player ranking, carrying
and other exceptional target-selection branches, and precise whole-engine
update ordering, remain separate recovery work. Its existing flat-height floor guard and all map hazards also remain
outside the verified contact helper. Gameplay damage, hit reactions, knockouts,
HUD changes and Windows routing need the arena's separate integration tests;
passing this helper alone does not establish those systems.

Successful original hits also start eight incremental target-facing rotation
ticks (`0x8003729C`, `0x80037BF4`, `0x80037E0C`). The arena adapter currently
retains its prior facing; that steering path is another explicit remaining item.
