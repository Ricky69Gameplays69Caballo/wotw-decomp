# Whole-game checkpoint 359 — stale older suites reviewed

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

No new routine. This checkpoint resolves the open note from checkpoint 347 about stale older suites.

## What was checked

- The inventory ingests only four of the stale reports: `field-accessors`, `small-list-insert`, `sram-status` and `hud-render`. Their verifiers (`verify_field_accessors.py`, `verify_small_list_insert.py`, `verify_sram_status.py`, `verify_hud_render.py`) exist. All four were re-run and passed, and their reports now match the current sources.
- The other stale reports are not ingested by the inventory, so they do not affect the count. Their verifiers either write differently named reports (`audio-reader-empty-opcode-path`, `environment-render-ordinary-statuses`, `collision`), or their sources are gone (`app-render-environment`, `func-80082D38`, `func-800C0D88`, `player-combat-prepare-target-helper-call`). `merged-gameplay-audit.json` is an audit output, not a routine report.
- The four refreshed suites did not change the inventory count (still 1,535), so they were already accounted for or add no routine credit.

## Build and inventory

- Inventory unchanged: **1,535 / 2,385 routines verified**, 302,012 verified bytes (**36.49% of game code**), 495 assembly fallbacks (458,108 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.49%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Stale reports whose sources are gone cannot be refreshed; they remain excluded.

## Next work

- Deferred routines as listed in checkpoint 348 (r12 return, varargs, MMIO, stack arguments, DSP, OS range).
