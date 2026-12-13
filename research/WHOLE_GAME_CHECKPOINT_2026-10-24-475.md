# Whole-game checkpoint 475 — media loader and recovery path drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added a first-draft structural recovery for `func_80008454` (860 bytes), the paired-file loader. It constructs padded names from global descriptors, copies descriptor blocks, reads two files into staging memory, and copies payload segments to a global destination. Exact file meanings and the caller ABI remain unresolved.
- Added a first-draft structural recovery for `func_80008C34` (1,164 bytes), an emergency display/recovery path. It checks a guard and disc state, cancels/restores rendering, configures GX for a direct display path, fades audio over 60 retraces while copying display frames, then selects system reset/recovery behavior. Exact display vertices and reset semantics remain unresolved.
- Registered both as unverified candidates in `research/unverified_candidates.cpp` and `.ld`.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run. The function bodies are still documentation markers, not executable translations.

## Inventory snapshot

2,428 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 167 reconstructed-unverified candidates (68,412 bytes) and 275 assembly fallbacks (373,092 bytes).

## Next work

Continue with `func_8000A504` in `asm/text_0x80009f44.s` at `0x8000A504` (856 bytes).

=== END CURRENT WHOLE-GAME STATUS ===
