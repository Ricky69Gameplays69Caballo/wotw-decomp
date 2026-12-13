# func_8009EF34 draft — UNVERIFIED

An explicitly **UNVERIFIED** candidate for `func_8009EF34` at `0x8009EF34`
(644 bytes) is in `research/whole_routine_candidates.cpp`. It checks a CARD
header pair, recomputes the 0x1FC-byte pair of 16-bit sums, validates twelve
sequence bytes against locked SRAM using the observed LCG constants, releases
SRAM, and compares the final sequence value.

The 64-bit PRNG state reconstruction and checksum interpretation are drawn
from static register flow and have not been tested. No build or verifier was
run; the fallback is not credited.
