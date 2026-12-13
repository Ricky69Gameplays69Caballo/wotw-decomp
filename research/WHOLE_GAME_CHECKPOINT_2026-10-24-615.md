# Whole-game continuation checkpoint 615 — unverified SI interrupt draft

## Objective

Continue replacing assembly fallbacks with readable source drafts. All newly
written candidate code in this checkpoint is explicitly **UNVERIFIED**. No
compiler, verifier, emulator, DOL routine, or original build was run.

## Added this checkpoint

- Drafted the `func_80090F04` assembly-fallback span (`0x80090F04`, 1,600 bytes)
  in `research/whole_routine_candidates.cpp`.
- The inventory span includes `func_80090F04` and the local interrupt entry at
  `0x80091200`; both are represented with clearly named unverified candidate
  code.
- Analysis notes and unresolved assumptions are in
  `research/SI_INTERRUPT_REGION_FIRST_DRAFT.md`.
- Static symbol lookup confirms `VIGetCurrentLine` at `0x80098A08`. This is
  source cross-reference only, not behavioral verification.

## Inventory accounting

The saved authoritative snapshot `research/FULL_GAME_PROGRESS.json` remains
unchanged and lists **237 assembly fallbacks** (252,572 bytes). The new draft
receives no count or byte credit. `WORKSPACE_STATUS.txt` contains older verified
milestone information; do not treat an unverified draft as a verification
update.

## Resume point

Next saved fallback by address: `SIRegisterPollingHandler` at `0x800915DC`,
204 bytes, in `asm/text_0x80079644.s`. Continue with static reading and explicit
unverified labeling only unless the user changes the no-verification request.
