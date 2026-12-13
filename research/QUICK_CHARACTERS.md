# Native Quick character and costume selection

`port/quick_characters.cpp` continues [QUICK_WIDGETS.md](QUICK_WIDGETS.md) with
native character cycling, costume cycling/apply, the full costume reset,
update-request flag and both widget input handlers. The extended dispatcher
and integrated update/process can execute all recovered widget input handlers.
This is a CPU development API; the interactive Quick selection screen, original
entry, match loading and gameplay remain unfinished.
The frame continuation now recovers linked updates, portrait fades/scaling and
costume sparkles; see [QUICK_FRAMES.md](QUICK_FRAMES.md). The character API below
keeps its previous animation boundary for standalone comparisons.

## Recovered routines

| Original entry | Native operation |
| --- | --- |
| `0x80011dd4` | Reset costume control and resize all twenty sprites |
| `0x80012240` | Previous costume index |
| `0x800122cc` | Next costume index |
| `0x80012358` | Apply selected costume ID to frontend choices |
| `0x800123a8` | Request costume update |
| `0x80012988` / `0x8001288c` | Previous / next character |
| `0x8002103c` | Character input, costume reset and character cycling |
| `0x8002195c` | Costume input, availability check and apply |
| `0x80020978` | Dispatcher with all widget handlers enabled |
| `0x8001facc` / `0x8001ea6c` | Integrated update / process |

The verifier executes the original bodies, including their virtual reset call,
twenty-sprite scale helper, individual image size calculation and dispatch.
Texture dimension queries, reference viewport, physical input, sound requests
and the remaining linked-animation walker are observed platform boundaries.

## Character rules and order of operations

The selector cycles through eleven IDs, skipping zero availability words in
the runtime table at `0x801a5b8c`. Nonzero values are accepted without reducing
them to a boolean enum. Frontend `+0x5be` and the first slot's choice affect
the original loop: with a zero flag, first-slot IDs 8/9 prevent accepting a
candidate. For the first slot's own cycling, that skips IDs 8/9; another slot
can encounter a loop with no reachable result. The native development API
bounds a scan to eleven IDs and rejects such requests atomically.

The character handler targets `columns[player]`, independently of the selected
control's apparent owner. It first resets that column's costume control, requests
its update, shows it and applies index zero from its current character's costume
record. Only then does it cycle the character and update the portrait's cached
character byte at `+0x8ed`. Thus the costume cache/choice can still refer to the
previous character immediately after input. The native code preserves this
ordering; the later costume animation/update consumer remains to be recovered.
Key IDs 7/8 use the same short-circuit and key-7 priority as the other widgets.
Character cycling requests sound 4.

## Costume control and reset

Each bottom control occupies `0x740` bytes at Quick `+0x426c + column*0x740`.
Its internal slot byte `+0x738` is a separate value: cached character, selected
costume index and update request are at `+0x739/+0x73a/+0x73c`. Cycling and apply
use this internal slot, while the outer availability check uses the actor's
target column. Verification varies both independently.

The six-byte runtime costume record contains up to five costume IDs and a count.
Previous decrements a nonzero index without refreshing the cached character;
at zero it refreshes the character and wraps to count minus one. Next refreshes
the cache, increments when below count minus one, otherwise wraps to zero.
Both request sound 0. Apply refreshes the cache and copies the indexed ID to
frontend `+0x568 + slot*0x17`. The outer input handler requests sound 1 and
preserves state when the target character has at most one available costume.

Reset hides the control, selects index zero, and sets both scale factors of all
twenty sprites at `+0x264 + n*0x2c` to the original float `0.35`. It recalculates
normalized sizes using resolved texture metadata and a 640x480 reference
viewport, preserving single-precision multiplication/division order and half
sizes. It resets `+0x724/+0x734/+0x73c`, restores floats `0.75/0.35/0.01` at
`+0x728/+0x72c/+0x730`, and refreshes the cached character. Bindings, positions,
colors and unrelated object bytes are preserved.

## Rules and asset inputs

The verification fixtures execute original default initialization at
`0x80029b14`, full costume initialization at `0x80029b8c` with argument 1, and
character unlocking at `0x80029aa0`. Their selection records agree with the
original data blocks at `0x80173f60` and `0x80173e90`. The default begins with
two available characters and one costume per character; the unlocked fixture
has eleven available characters and the original per-character costume lists.
This does not implement save loading or a persistent unlock system.

`QuickCharacterRules` carries those read-only availability/costume records and
the asset adapter's resolved dimensions for the twenty-two FE.gmf bindings.
The oracle obtains dimensions through the already recovered original GMF
reader, and checks the runtime tables plus surrounding guards for writes.
Costume image width/height requests are effects 19/20; viewport requests retain
effect 18. Image bindings use portable file and texture identities.

## Development protocol and verification

`--serve-quick-characters` extends the 4488-byte widget record to 7496 bytes:
eleven availability words, eleven six-byte costume records plus two zero pad
bytes, four costume records (nine words plus twenty eight-word images each),
four portrait-cache words, and twenty-two width/height metadata pairs.
Operations 0..11 follow the table above, with previous/next character separate.
For direct helpers, the request's player field identifies the widget/character
slot; for input handlers and dispatcher it identifies the actor.

The original object, complete frontend, ordered effects, read-only rules,
global state and guards are compared. The state covers all eighty costume
sprites, per-control visibility, indices, cached characters, reset floats,
portrait caches and the previously recovered selection/widget fields. Counts
0..5 and safe index values 0..4 are supported; out-of-range character IDs,
unsafe sprite bindings/dimensions, nonfinite floats and nonterminating character
scans are rejected. A direct decrement from zero with a zero costume count is
also rejected to avoid the original byte underflow to 255. Failed requests
echo the entire original state with zero effects.

The legacy match, selection and widget protocols retain their earlier layouts
and boundaries for standalone comparisons. They do not silently gain new
character mutations. The full research runner validates
`build/pc/quick-character-verification.json` against the DOL, source, executable
and FE.gmf hashes before including it in `build/research/summary.json`.

The focused run passes 37,554 comparisons: 128 resets, 5,104 previous costume,
5,280 next costume, 5,280 apply, 5,280 update flag, 2,993 previous character,
2,993 next character, 1,408 character input, 7,680 costume input, 832 dispatch,
171 update and 405 process calls. It compares 252,201 ordered effects, covers
all 2,047 nonempty unlock masks and 512 stateful steps, and atomically rejects
nineteen malformed or unreachable requests. No character/costume handler
boundary is used in these comparisons.
The full research runner passed on 2026-10-12, including every existing RNG,
event, asset, texture, font, frontend, navigation, mode, Options, Fight Settings,
Audio and Quick setup/selection/widget suite for the same executable. Source,
executable and asset hashes were validated by the combined status tool. The run
log is `build/research/character-continuation-run.log`; the combined report is
`build/research/summary.json`.

Next work is the linked-control animation/update walker, the costume widget's
later update consumer, original Quick entry and complete selection rendering,
then match loading and gameplay. The interactive preview still contains the
existing mode, Options, Fight Settings and Audio screens.

## Next frame-consumer targets

Constructor/init tracing resolves the actual `+0x18/+0x1c` virtual update
entries for all 51 linked controls. Forty-three use the original empty
`0x80010658` method; four portraits use `0x800125ec`; four costume controls
use `0x80012210`. Every observed this-pointer adjustment is zero. The linked
walker at `0x80014408` traverses this chain and returns 4 after updating it;
the existing process API still records the walker as a boundary.

The visible costume update calls `0x80011194` on its embedded animation object
at `+0x150`. The costume rendering consumer at `0x80011f2c` also changes
animation scales/phase, handles the update-request flag, positions the selected
costume, resolves its artwork and submits sprite draws. Both paths need to be
recovered before claiming complete costume-frame behavior. Portrait update
`0x800125ec` has further float/sine calculations and embedded animation. These
are static/traced recovery targets, not additional verified native routines.
