# Checkpoint 623: SI type query drafts

Added explicitly **UNVERIFIED** C++ drafts for `SIGetType` at `0x80092298`
(452 bytes) and `SIGetTypeAsync` at `0x8009245C` (316 bytes) to
`research/whole_routine_candidates.cpp`. They transcribe the cached type
polling thresholds, async callback registration, and SI query call from the
assembly listing. See `research/SI_GET_TYPE_FIRST_DRAFT.md`.

The SITransfer candidate documentation was also updated to record that its
main entry, alarm callback and completion callback now have static drafts.
No candidate was compiled or executed. No verifier was run. The authoritative
inventory is unchanged at 237 assembly fallbacks; all new candidates remain
uncredited and explicitly unverified.
