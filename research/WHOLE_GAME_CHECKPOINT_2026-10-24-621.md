# Whole-game decompilation checkpoint 621

Draft-only work. No build, emulator, verifier, or test was run.

## SI transfer progress

- Added an explicitly **UNVERIFIED** partial common-tail draft for the local
  SI completion callback at `0x80092000`. It models clearing the channel's
  wireless ID and draining four callback slots, clearing each before call.
- Updated `research/SI_TRANSFER_FIRST_DRAFT.md` with the remaining omissions.
- `SITransfer` itself remains incomplete: the wireless-controller
  classification and conditional follow-up transfer branches are not yet
  represented. The alarm retry and transfer-queue paths remain draft-only.

## Inventory

The saved inventory remains at 237 assembly fallbacks. No draft is credited
and inventory outputs were not changed.

## Next

Continue translating the branch predicates and data flow in
`0x80092000` that decide whether to start the `0x4E` wireless identification
transfers, update wireless IDs, or enter the common callback tail. Keep all
new source explicitly **UNVERIFIED** and do not verify it.
