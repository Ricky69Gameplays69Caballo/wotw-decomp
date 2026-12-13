# `func_800270FC` first draft

**Address:** `0x800270FC`  
**Length:** 580 bytes  
**Status:** first-draft C translation; not verified or built.

The handler initializes the participant control subsystem and visits four
participant indices. For each it queries action IDs 6 and 5 and dispatches
their corresponding child callbacks from the table at `self+0x1C` (entries at
`+0x40/+0x44` and `+0x48/+0x4C`). It then processes action 2 as an immediate
sound/reset path returning 11; action 1 on the special child at `self+0xB0`
plays sound 19, copies the current byte to game-global `+0x2CA`, and returns
16. Remaining action IDs 1/4 set a positive change, while ID 3 sets a negative
change. If a change was requested, the function plays sound 19 and, when the
selected child pointer equals `self+0x20`, adjusts the signed cursor byte at
`+0xAC` and reloads a resource using ID `0x5F + cursor`. The ordinary return
is 12.

The source is in `research/unverified_candidates.cpp`. Action meanings and
child table names remain provisional. All absolute call targets and branch
conditions were read from `asm/text_0x8001009c.s`; no verifier, compiler, or
build was run.
