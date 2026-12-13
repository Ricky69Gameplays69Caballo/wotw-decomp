# `func_80027360` first draft

**Address:** `0x80027360`  
**Length:** 288 bytes  
**Status:** first-draft C translation; not verified or built.

The function reads the current participant manager from game-global offset
`+0x518`, then walks its `+0x560` table using 0x17-byte records. For each
record, it scans the number of items in byte `+3`; a zero byte at the item
index enables a bit selected by the corresponding byte at `+0x0E`. The
resulting low-byte mask is passed with `game + 0x500` to `func_80009190`.

It then loads default layout floats from `0x800F2594` and `0x800F2598` into
globals `0x80173E7C` and `0x80173E78`. If the text-language query returns 3,
it replaces those globals with values from `0x800F259C` and `0x800F25A0`,
writes the first value to object `+0xF0`, and calls `func_80010E74` on object
`+0xB4` with the second value.

Source is in `research/unverified_candidates.cpp`. The table's semantic names
remain unknown; the `slw` operation was represented with the PowerPC low-five-
bit shift rule. No verifier, compiler, or build was run.
