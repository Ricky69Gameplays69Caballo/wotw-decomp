# func_8009F1B8 draft — UNVERIFIED

An explicitly **UNVERIFIED** candidate for `func_8009F1B8` at `0x8009F1B8`
(576 bytes) is in `research/whole_routine_candidates.cpp`. It checks the
16-bit checksum pair for each of two 0x2000-byte pages, clears the selected
page pointer when a page is invalid, returns the invalid-page count, and
writes the selected page index when an output pointer is supplied. If both
pages pass and no current page is set, it compares the signed sequence values
and copies the opposite page into the selected buffer.

This is a high-level transcription of the assembly. The page selection and
copy direction have not been compared with runtime behavior. No build or
verifier was run; the fallback remains uncredited.
