# func_8009DDDC draft — UNVERIFIED

An explicitly **UNVERIFIED** candidate for `func_8009DDDC` at `0x8009DDDC`
(436 bytes) is in `research/whole_routine_candidates.cpp`. It disables
interrupts, requires an active CARD slot, stores the optional ready/completion
callbacks, installs the local callback address, requests the EXI operation,
selects the device, cancels the prior alarm, and schedules the retry according
to the command byte before restoring interrupts.

The alarm-delay arithmetic and helper argument conventions mirror the draft
for `func_8009DAA0` and have not been verified. The inventory entry remains
uncredited; no build or verifier was run.
