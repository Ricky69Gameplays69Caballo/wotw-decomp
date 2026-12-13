# Checkpoint 624: SI sampling-rate draft

Added an explicitly **UNVERIFIED** candidate for `SISetSamplingRate` at
`0x80092708` (228-byte inventory entry) in `research/whole_routine_candidates.cpp`.
The routine clamps the sampling index, stores it, selects the XYNTSC table
region from the TV format, applies the interlace multiplier, and calls
`SISetXY`. Details: `research/SI_SET_SAMPLING_RATE_FIRST_DRAFT.md`.

This follows the SIGetType and SIGetTypeAsync drafts at `0x80092298` and
`0x8009245C`. No build, verifier, or execution was performed. None of these
candidates is credited in the inventory; 237 assembly fallbacks remain.
