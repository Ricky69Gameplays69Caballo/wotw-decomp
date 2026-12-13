# Card transfer setup — UNVERIFIED first draft

This is an explicitly **UNVERIFIED** draft of `func_8009DDDC` at
`0x8009DDDC` (436 bytes). It models the card-block availability gate,
callback/context pointer updates, transfer preparation, EXI selection,
alarm cancellation, and command-dependent alarm scheduling. The OS, EXI, and
alarm routines are passed as host callbacks.

Command states `0xF1` and `0xF4` use the card block's wait-budget field;
`0xF3` derives a fixed alarm delay from the GameCube timebase scaling
constant. The budget-to-alarm conversion and callback service semantics are
still abstracted, so this remains a partial source recovery. The implementation
is `CardTransferSetup_UnverifiedDraft` in
`research/unverified_candidates.cpp`.

No compiler, build, test, verifier, emulator, original-code execution, or
inventory regeneration was run. The latest inventory snapshot still reports
237 assembly fallbacks; this draft has not been credited in that count.
