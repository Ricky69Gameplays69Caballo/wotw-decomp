# Whole-game checkpoint 474 — card transaction state worker

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified first-draft structural recovery for `func_80007E74` (908 bytes) from `asm/text_0x800037c0.s`. It is a five-phase card/storage transaction worker: request validation/start, asynchronous operation polling and 0x2000-byte transfer setup, follow-up operation, status-bit update plus `CARDSetStatusAsync`, and finalization. Terminal paths release the request and return status values; exact field/API meanings remain tentative.
- Registered it as an unverified candidate in `research/unverified_candidates.cpp` and `research/unverified_candidates.ld`.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,428 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 165 reconstructed-unverified candidates (66,388 bytes) and 277 assembly fallbacks (375,116 bytes).

## Next work

Continue with the next assembly fallback, `func_80008454` at `0x80008454` (860 bytes).

=== END CURRENT WHOLE-GAME STATUS ===
