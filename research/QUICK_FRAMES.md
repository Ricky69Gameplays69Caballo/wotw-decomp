# Native Quick selection frame updates

`port/quick_frames.cpp` continues [QUICK_CHARACTERS.md](QUICK_CHARACTERS.md)
with the actual linked update traversal, portrait frame behavior, costume
animation updates and shared sparkle/RNG state. It integrates those routines
into the native process before input handling, matching the original order.
Complete selection rendering and original entry remain unfinished; this API
does not add a Quick Game screen to the interactive preview.

## Original routines and state

| Original entry | Native path |
| --- | --- |
| `0x80011194` | Twenty-sprite sparkle update |
| `0x80012210` | Visible costume's embedded sparkle update |
| `0x800125ec` | Eleven portrait fades, scale/phase update and selected sparkles |
| `0x80014408` | Complete 51-control update traversal |
| `0x8001ea6c` | Integrated frame/input/Start process |
| `0x800814ec` | Original bounded sine kernels and argument reduction |

The constructor's traversal order contains four portrait controls and four
costume controls, alternating by player column. The other forty-three methods
are the original empty `0x80010658`. The walker returns 4; top-level process
ignores that return and continues with input. The native implementation preserves
this order because all eight animations consume one shared RNG stream.

The sparkle helper always visits twenty sprites. It binds SPRK when saved
spark mode `0x801a5bfc` is zero and SPR2 otherwise, recalculates image dimensions,
adds a wrapping delta to opacity, clamps unsigned results above 127 to 128 and
negates the delta. If opacity is then zero, it negates the delta again and draws
a new angle in 0..359 through the game's random-number routine. RGB, positions
and color pointers remain unchanged. Native state carries all 624 generator
words and its index, including automatic default seeding and refill behavior.

A costume control updates its embedded animation only when visible. A portrait
updates its sparkles when its selected word `+0x4c` is nonzero, even while hidden.
All eleven portrait opacity words are handled independently. Unselected images
subtract the signed step byte without a floor clamp; the selected image changes
only when visible. Its opacity increment uses the original unsigned clamp and
wrapping arithmetic. Unknown cached character bytes leave all eleven images
on the unselected path.

The visible selected portrait computes sine from the old phase, advances phase
and rate, reduces phase by one turn when needed, adjusts amplitude and resizes
its selected image. Each single-precision operation follows the original order.
The first portrait image's width/half-height aliases to common control flags
and suffix are synchronized, including before cursor placement later in process.

## Native sine and asset boundaries

`port/quick_sine.cpp` recovers the original float sine/cosine kernels and
small/medium argument reduction, with exact coefficient words and explicit
fused operations. It supports finite magnitudes through float word `0x43490f80`
(approximately 201.061 radians), covering normal portrait phases. It calls no
host sine function. Larger arguments and nonfinite inputs are rejected; the
large multiword reducer remains a separate target.

Sparkle bindings have their own two-label namespace: 0 is SPRK and 1 is SPR2.
The existing costume image view uses frontend token 0 for SPRK and the new
token 22 for SPR2. The frame API reconciles these aliases and carries actual
SPRK/SPR2 dimensions from FE.gmf (both 128x128). Legacy character APIs keep
their twenty-two-label layout and still reject token 22 as an input binding.
Internal character metadata has a twenty-third entry so character reset after
a SPR2 frame sizes the correct texture. Dimension queries and the 640x480
reference viewport remain platform observations.

Effects 21..24 record sparkle binding, width, height and random angle results;
effect 25 records the sine argument/result bits. Previous sizing, input and
sound effects keep their IDs. RNG and sine are actual native reconstructions,
and their original bodies execute during comparisons.

## Verification and development protocol

`--serve-quick-frames` uses a 16,704-byte state record: the previous 7,496-byte
character record, five sparkle-mode/metadata words, generator index plus 624
words, four costume angle/delta/opacity arrays, and four portrait records.
Each portrait includes five float fields, the step byte as a word, eleven
image/color records and its twenty-sprite animation. Costume image floats and
bindings are serialized only in the existing character view; they are not
duplicated. Operations 0..5 are direct sparkle, costume, portrait, linked
walker, integrated process and direct sine. Direct sine uses the selected
portrait phase field as its input angle and returns the result bits.

The passing focused run compares 10,697 calls: 256 sparkle, 48 costume update,
1,152 portrait update, 64 complete walks, 320 integrated process and 8,857 sine
calls. It compares 276,225 ordered effects, all 624 RNG words/index, full modeled
state, every frontend byte and unexpected writes across the complete Quick
object and guarded global regions. Original RNG, sine, sprite-sizing and
virtual update bodies execute; these are not replaced with native expectations.
Coverage includes visibility/selection combinations, all eleven character IDs
and an unknown cache, both sparkle labels, signed opacity steps, arbitrary
wrapping particle deltas, seed/refill boundaries, sine threshold neighborhoods,
256 stateful process steps and Start/tournament/back/popup paths. Seventeen
malformed or out-of-domain requests are rejected atomically.

The report is `build/pc/quick-frame-verification.json`. The full runner validates
the DOL, executable, source and texture hashes before including it in
`build/research/summary.json`. Earlier APIs retain their boundaries and wire
formats for standalone verification. Independent development checks also passed
512 sparkle comparisons and 23,506 sine comparisons; the reproducible combined
runner uses the tracked frame verifier above.
The full research runner passed on 2026-10-12, including all existing RNG,
event, asset, texture, font, frontend, navigation, mode, Options, Fight Settings,
Audio and Quick setup/selection/widget/character suites for this executable.
The combined status tool validated source, executable and asset hashes. The
run log is `build/research/frame-continuation-run.log`; the final report is
`build/research/summary.json`.

Next work is original entry, the six linked render methods, five costume-artwork
sprites distinct from the twenty animation sprites, value-widget rendering,
portrait draw composition and the rejection modal. Original-only evidence and
concrete targets are recorded in [QUICK_FRAME_NEXT.md](QUICK_FRAME_NEXT.md).
Match loading and gameplay remain unfinished.
