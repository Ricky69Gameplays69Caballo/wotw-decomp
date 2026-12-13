# `func_80026E5C` first draft

**Address:** `0x80026E5C`  
**Length:** 184 bytes  
**Status:** first-draft C translation; not verified or built.

The routine reads the participant manager from game-global offset `+0x518`
and scans its `+0x560` table. It uses the count at manager `+0x5BC`, 0x17-byte
participant records, an item count at entry `+3`, and parallel byte arrays at
entry `+0` and `+0x0E`. For each zero byte in the first array it sets the bit
specified by the matching second-array byte, wrapping the shift amount to the
low five bits as the PowerPC `slw` instruction does. It passes the resulting
low-byte mask as the second argument to `func_80009190(game+0x500, mask)`.

The table's semantic meaning is still unknown. Source is in
`research/unverified_candidates.cpp`; no verifier, compiler, or build was run.
