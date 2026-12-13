# Whole-game decompilation checkpoint 618

Draft-only continuation; no build, emulator, verifier, or test was run.

## Added

- Unnamed SI transfer-start routine at `0x80091850` (524 bytes), drafted in
  `research/whole_routine_candidates.cpp` and labeled **UNVERIFIED**.
- Analysis note: `research/SI_TRANSFER_START_FIRST_DRAFT.md`.

The draft maps interrupt exclusion, single-active-channel rejection, SI error
masking, global transfer state, transmit word staging, and control/status
assembly. Edge cases and register semantics remain unchecked.

## Inventory

The saved inventory remains at 237 assembly fallbacks. This draft is not
credited and inventory outputs were not changed.

## Next

The next genuine fallback by address is `SIGetResponse` at `0x80091D44`
(336 bytes). Continue with an explicitly **UNVERIFIED** source draft only.
