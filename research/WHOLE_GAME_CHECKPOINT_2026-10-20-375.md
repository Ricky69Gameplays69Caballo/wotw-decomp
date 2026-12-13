# Whole-game checkpoint 375 — func_8007EDB8 (r12-return routine) assessed

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## No routine credit

The inventory is unchanged at **1,546 / 2,385 routines verified** (36.64% of game code). No candidate was added to `research/whole_routine_candidates.cpp`.

## Assessment of func_8007EDB8 (56 bytes)

- The routine makes no calls and touches no memory. It computes a value from `r10` (a flag) and `r4` (a bit field) with `li`, `cmpwi`, `andi.`, `rlwinm.` and conditional moves, and it returns the value in **`r12`**.
- The logic itself is easy to model.
- The obstacle is the calling convention. A C++ function returns its value in `r3`, not `r12`, and the inventory credits a routine only when its convention matches the original. Crediting it would need an ABI adapter (as done for the Kitchen routine), which copies the candidate's result into `r12`. The adapter is not written.

## Decision

Left as an assembly fallback with no credit. The next step is either an adapter that maps the candidate's `r3` result to `r12` and a verifier comparing `r12`, or a documented exception in the inventory for `r12`-return routines.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
