# func_8009F3F8 draft — UNVERIFIED

An explicitly **UNVERIFIED** candidate for `func_8009F3F8` at `0x8009F3F8`
(0x284 bytes) is in `research/whole_routine_candidates.cpp`. It validates two
0x2000-byte pages at `block->buffer + 0x2000` and `+0x4000`, checking the
stored checksum pair, then the number of zero-valued header halfwords from
index 5 up to the block's header-length field. Failed checks clear the current
page pointer and contribute to the returned invalid-page count.

When both pages pass and no page pointer is selected, the routine compares
their signed sequence values at offset 4, chooses an index, stores that page
pointer, and copies the other page over it. If a page is already selected, it
reports which of the two page pointers it matches. A non-null output pointer
receives the selected index (or the most recently invalidated index when a
page failed).

This is a transcription from assembly only. No build, verifier, or runtime
comparison was run; the fallback remains uncredited.
