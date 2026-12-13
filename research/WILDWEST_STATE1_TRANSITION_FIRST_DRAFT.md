# Wild West state-1 transition — UNVERIFIED partial draft

Static C++ draft for the state-1 to state-2 transition in
`func_80077ED4`, DOL `0x80078CD8–0x80078D88`. No build or differential
verification was run.

Source: `research/unverified_candidates.cpp`,
`WildWest_State1ToState2_PartialDraft`.

The fragment increments +0x80 and transitions on 0xB4 ticks, sets state +0xC4
to 2, clears +0xC40, +0x80, and +0xC3C, selects a record from a table with
0x2D4-byte entries, dispatches the record/path helpers, and requests effect
0x14 using the float at `0x800F6954`.

Resource selection, helper semantics, and effect-call ABI are represented as
host callbacks. The routine is still incomplete; no inventory credit is
claimed for this partial branch.
