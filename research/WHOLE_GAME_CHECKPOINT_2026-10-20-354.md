# Whole-game checkpoint 354 — InitCallback DSP mailbox handshake

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 112-byte routine `InitCallback(argument)` to `research/whole_routine_candidates.cpp`. It selects a sub-block of `__CARDBlock` at `0x801EF950`, or `0x801EFA60` when the argument is not `0x801EF980`; reads the word at `+0x80`; sends the sentinel `0xFF000000` over the DSP mailbox (`DSPSendMailToDSP`, `0x800D09B8`), polls `DSPCheckMailToDSP` (`0x800D0980`) until it returns 0, then sends that word and polls again.

## Verification

`tools/verify_whole_routine_initcallback.py` passes **96 pristine-DOL comparisons**. `DSPSendMailToDSP` and `DSPCheckMailToDSP` are intercepted; the sends record their word and the checks return a finite scripted list of nonzero values followed by zero, so the polling terminates identically in both runs. The block region is randomized and compared in full. All call targets are decoded from the DOL and asserted.

A first attempt failed because the block address was miscomputed: `lis 0x801F` with `addi -0x6B0` gives `0x801EF950`, not `0x801FF950`. The candidate and verifier were corrected; the verifier's memory comparison caught the error.

Report: `build/research/whole-routine-initcallback-verification.json`

## Build and inventory

- All 35 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,531 / 2,385 routines verified**, 301,520 verified bytes (**36.43% of game code**), 499 assembly fallbacks (458,600 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.43%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- DSP mailbox hardware behavior is not modeled; the two mailbox calls are intercepted.

## Next work

- Stale older suites from checkpoint 347 remain to be re-run.
- Deferred items as listed in checkpoint 348.
