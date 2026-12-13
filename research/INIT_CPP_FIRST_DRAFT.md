# `__init_cpp` first source draft — UNVERIFIED

Routine: `__init_cpp` at `0x8008E8EC`, inventory span 84 bytes.

Candidate: `research/unverified_candidates.cpp`, function
`InitCpp_UnverifiedDraft` and host `InitCppHostDraft`.

The draft walks 32-bit function pointers beginning at `0x80189E08`, invokes
each non-null constructor through a host callback, and stops at the first null
entry. The constructor table's meaning and initialization context are not
independently confirmed here.

This source draft is explicitly **UNVERIFIED**. It has not been compiled,
linked, executed, compared against the original, or credited in the inventory.

The saved inventory snapshot remains at 237 assembly fallbacks. It was not
regenerated for this draft.
