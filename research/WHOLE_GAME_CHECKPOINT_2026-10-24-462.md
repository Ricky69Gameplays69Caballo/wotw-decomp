# Whole-game checkpoint 462 — Ship arena routines first drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added or refined

- Corrected the inventory span for `func_80074404` to 412 bytes, including its final `blr` at `0x8007459C`; the following local entry begins at `0x800745A0`.
- Added an explicitly **unverified first draft** for `func_800745A0` (596 bytes), covering Ship arena animation setup, timer selection, position copies, slot/list initialization, geometry reset, and two effect spawns.
- Added an explicitly **unverified first draft** for local entry `func_800747F4` (300 bytes), covering camera control-point cleanup, conditional player unfreezing, and arena bookkeeping reset.
- The existing `func_80074404` draft remains unverified. Its iterator records, arena field names, and helper ABI still need later validation.
- Added the function boundaries in `tools/build_full_game_inventory.py` and address associations in `research/unverified_candidates.ld` so following local code remains separately visible as assembly fallback.

## Inventory snapshot

The latest bookkeeping output reports 2,391 total functions, 1,631 verified functions, 318,616 verified total-code bytes, and 298,200 verified game-specific bytes (38.64%). There are 116 unverified candidates (35,664 bytes) and 289 assembly fallbacks (405,840 bytes).

The generated verified count and bytes remain one function / 984 bytes below checkpoint 460. This inventory shift followed the Ship local-function boundary split and remains unresolved; do not interpret it as a new verification result. No candidate verifier, compiler, original-source build, or runtime was run. Only inventory bookkeeping was refreshed.

## Next work

Continue drafting missing game-specific routines. The next contiguous Ship arena routine at `0x80074920` (1,276 bytes) remains assembly fallback. Preserve the no-verification constraint and keep all new source clearly labeled as first draft.
