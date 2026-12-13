# Wild West state-0 transition — UNVERIFIED partial draft

This is a static C++ draft for part of `func_80077ED4`, covering the
idle-to-state-1 transition at `0x80078B94–0x80078CD8`. It was not built or
compared against the DOL.

Source: `research/unverified_candidates.cpp`,
`WildWest_State0ToState1_PartialDraft`.

The fragment increments the state timer at +0x80 and takes the transition
when it equals the duration at +0x84. It sets state +0xC4 to 1, conditionally
adds camera control points from +0x88 and +0x94 for sentinel IDs +0xA0/+0xA1,
requests a random delay in [fps, 2*fps], sets the active marker +0xA4, and
starts observed sound IDs 11, 4, and 3 with event slots at +0xAC, +0xB4, and
+0xBC.

These engine services are callback abstractions; their original implementation
and handle-copy semantics are not modeled here. This is not a full routine
recovery. Other states, tornado acquisition, force geometry, and the
state-1-to-state-2 transition remain open.
