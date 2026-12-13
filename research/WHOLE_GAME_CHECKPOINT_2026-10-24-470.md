# Whole-game checkpoint 470 — Cabin initialization and state first drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the Cabin initializer's 3,200-byte inventory span (`0x80069C2C–0x8006A8AC`) into four instruction-bounded entries: resource/geometry initialization (1,312 bytes), transient cleanup (420 bytes), event/variant setup (1,416 bytes), and an audio-event wrapper (52 bytes).
- Added clearly marked **FIRST DRAFT / unverified** C++ for each entry. The drafts cover authored geometry ID lookup and renderer-record copies, static lighting setup, transient camera/audio cleanup, randomized event arrays, and the Cabin audio wrapper.
- Some helper addresses were resolved from assembly labels/call targets. Record meanings, several branch cases, ABI signatures, and the large event initializer's precise behavior remain provisional. These drafts do not claim matching equivalence.
- Ran only the inventory bookkeeping generator. No verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,415 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 149 reconstructed-unverified candidates (55,496 bytes) and 280 assembly fallbacks (386,008 bytes). The one-function / 984-byte verified-coverage discrepancy remains unresolved.

## Next work

Continue from the refreshed inventory. The next Cabin entry to inspect is `func_8006A8AC` at `0x8006A8AC` (948 bytes), followed by the remaining Cabin event/update and rendering routines.
