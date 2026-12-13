# Whole-game checkpoint 429 — re-rank; func_800BB9E4 to the hard list

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Re-rank

305 non-hard game-code fallbacks remain (the hard list now also includes `func_800BB9E4` and the FPU pair). The zero-call candidates were checked:

- `func_800BB9E4` (308 bytes, zero calls): paired-single (`psq_l`/`psq_st`) vertex blend with `fmadds`/`fsubs`. Moved to `research/HARD_ROUTINES_LIST.md` with the other paired-single routines.
- `func_8001FD74` (264 bytes, two verified callees): a four-entry loop that calls `func_800066C8`, then dispatches through function pointers loaded from a struct (`lha`/`lwz` then `blrl`) and calls `func_80010844`. Partly read (through `0x8001FE4C`); not yet ported.

## Changes

- Hard list: `func_800BB9E4` added.
- No new candidate or verifier in this checkpoint.

## Next

- `func_8001FD74`: finish reading from `0x8001FE4C`, then write the candidate and a verifier that intercepts `func_800066C8`, `func_80010844` and the two indirect targets (fixture hook addresses stored in the struct).
- Then re-rank the 264–300-byte group: `func_800ADEB0` (264, six callees), `func_80021850` (268), `CHR_ReturnFrameConstructor` (276), `func_800823FC` (284), `func_800AE944` (284), `func_800BC040` (288), `func_800BFB0C` (292).

## Status

- Verified (last pipeline run): 1,621 / 2,387 functions (38.36% of game code); 411 assembly fallbacks; the pipeline is unchanged by this checkpoint.
- The game is not fully decompiled. The hard list is not yet done, and about 305 non-hard fallbacks remain.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
