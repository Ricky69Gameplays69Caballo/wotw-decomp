# SISetSamplingRate draft — UNVERIFIED

Static candidate for `SISetSamplingRate` at `0x80092708` (228 bytes) is in
`research/whole_routine_candidates.cpp`.

It clamps the requested index to 11, saves it in the small-data word at
`0x80189A90`, selects an XYNTSC table region based on `VIGetTvFormat`, logs
unexpected TV formats and falls back to row zero, then reads the interlace
field bit from `0xCC00206C`. It multiplies the selected horizontal coordinate
by one or two and calls `SISetXY` (`0x80091AFC`).

This is an **UNVERIFIED** transcription from the assembly listing. No build,
verifier, or execution was performed. The source remains a candidate and the
inventory fallback count is unchanged.
