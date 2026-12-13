# Whole-game checkpoint 476 — 2D resource/cache and font helpers

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the former 856-byte span beginning at `0x8000A504` into eight local entries using their observed prologues/epilogues: size alignment (`func_8000A504`), file read/cache fill (`func_8000A548`), resource entry allocation/parse (`func_8000A624`), cached size/access (`func_8000A6B8`), resource object creation (`func_8000A728`), callback-table initialization (`func_8000A774`), and two per-object table/setup helpers (`func_8000A7F8`, `func_8000A82C`). The four bytes at `0x8000A544` are left as an assembly/alignment gap.
- Added an unverified structural draft for `Initialise__6CFonts` (1,052 bytes): two glyph-index/record initialization passes, font metrics and debug-console setup, cache reset, and text sprite shader/GDS initialization.
- Added draft markers/address mappings and the local-function size boundaries to the candidate inventory and inventory script.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run. These are descriptions/markers, not completed executable translations.

## Inventory snapshot

2,437 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 176 reconstructed-unverified candidates (70,312 bytes) and 275 assembly fallbacks (371,192 bytes).

## Next work

Continue with `func_8000AFB4` at `0x8000AFB4` (2,408 bytes), the next non-padding assembly fallback in address order.

=== END CURRENT WHOLE-GAME STATUS ===
