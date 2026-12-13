# Hell arena data-index initialization path — first draft

Address range: `0x8006DC7C–0x8006DCF4`, within the Hell special-event
assembly block in `asm/SpecialEvents/SE_Hell.s`.

## Recovered effects

At the exported entry `0x8006DC18`, the loader resolves the Hell geometry by
name, uses the returned index to select a `0x9C`-byte geometry record from the
global table at `+0x1E8`, stores that record pointer at object `+0x20`, and
loads the Hell BAD asset into object `+4`.

The helper reads an entry count from object `+8` and a table pointer from
`+0x14`. For each entry, it copies the word at table-entry `+4` (stride
`0x20`) to the object's index array at `+0x18` (word stride) and clears the
parallel byte array at `+0x1C`. It then iterates four player slots, clears a
word at `+0x24 + slot*0x18`, and stores sentinel `0xC7` at
`+0x38 + slot*0x18`.

The C loader draft `LoadAndInitialiseData__7CHellSE` and helper drafts
`func_8006DC7C`, `func_8006DCF8`, and `func_8006DDF0` are in
`research/unverified_candidates.cpp`. The `0x8006DC7C` helper preserves the
observed 8-bit loop counter behavior. The adjacent routine
`0x8006DCF8–0x8006DDEC` removes non-sentinel camera
control points for four slots, resets those sentinels, then calls
`TornadoRelease` with the zero vector and the constant at `0x800F60A0` for
active player records whose `+0xB8A8` word is nonzero.

The larger update path `0x8006DDF0–0x8006E16C` is drafted as
`func_8006DDF0`. It advances the BAD animation list,
processes four player records, decrements armed timers, checks three authored
target points against the player's BAD-derived object list using
`MATHS_VectorMagnitude`, releases tornado control when all checks pass, and
otherwise attempts to acquire camera control when the player's `+0xB820`
float is below a raw threshold. The `+0xB8A8`, `+0xB820`, `+0xB8B2`, and
`+0xB8B4` fields and constants from `0x800F60A4–0x800F60B4` remain
unconfirmed; floating-point comparisons and call ABIs are first-draft
interpretations.

Names and meanings of the object fields are still raw offsets. Inventory
bookkeeping now splits the four `blr`-delimited function bodies at their
assembly boundaries; that separation does not mean the first drafts were
verified.

No verification, compiler, build, or runtime was run.
