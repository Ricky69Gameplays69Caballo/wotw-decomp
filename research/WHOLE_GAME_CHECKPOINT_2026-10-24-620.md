# Whole-game decompilation checkpoint 620

Draft-only work. No build, emulator, verifier, or test was run.

## SI transfer progress

- Added a partial **UNVERIFIED** draft for `SITransfer` at `0x80091E94` and
  its local alarm callback at `0x80091E08` in
  `research/whole_routine_candidates.cpp`.
- Corrected the statically identified call targets to `__OSGetSystemTime`
  (`0x8008E868`) and `OSSetAlarm` (`0x80089278`).
- The separate completion callback at `0x80092000` is still missing its
  wireless type-classification and callback-dispatch branches. See
  `research/SI_TRANSFER_FIRST_DRAFT.md`.

## Inventory

The authoritative saved inventory remains at 237 assembly fallbacks. Neither
the SIGetResponse draft nor this incomplete SITransfer draft is credited.
Inventory outputs were not changed.

## Next

Continue static analysis of the `0x80092000` completion callback inside the
SI transfer assembly region, then finish the remaining `SITransfer` branches.
Keep candidate code explicitly **UNVERIFIED** and do not run a build or
verifier for this objective.
