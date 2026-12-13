# func_8009ED84 draft — UNVERIFIED

An explicitly **UNVERIFIED** translation of `func_8009ED84` at `0x8009ED84`
(432 bytes) is in `research/whole_routine_candidates.cpp`. It zeroes two
16-bit accumulators, consumes `byte_length / 2` source halfwords using signed truncation toward zero, adds
each value to one sum and its 16-bit one's complement to the other, then maps
an all-ones final sum to zero.

This captures the assembly's halfword arithmetic and unrolled loop as a simple
loop. No build or comparison was performed; the inventory entry remains
uncredited.
