# Whole-game checkpoint 468 — Banquet split and Beach setup first drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the formerly merged Banquet fallback at `0x80066258` into its three large entry blocks and three tail helpers. The inventory now records the expected spans: path interpolation (`func_80066258`, 612 bytes), timeline/animation processing (`func_800664BC`, 4,080 bytes), character and event rendering (`func_800674AC`, 1,216 bytes), plus helpers at `0x8006796C`, `0x8006798C`, and `0x80067990`.
- Added first-draft Beach arena code for the resource/record initializer (`LoadAndInitialiseData__8CBeachSE`, 1,128 bytes), transient-state/camera-point cleanup (`func_80067E00`, 152 bytes), a shadow/volume query (`func_80067E98`, 440 bytes), and a two-player proximity effect (`func_80068050`, 320 bytes).
- Added inventory boundary metadata for the Beach entries. Helper ABIs, memory-record layouts, field names, and parts of the behavior remain inferred; these are not claims of matching decompilation.
- No verifier, compiler, original-source build, or runtime was run. The inventory generator was run only to refresh bookkeeping.

## Inventory snapshot

2,404 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 136 reconstructed-unverified candidates (51,096 bytes) and 282 assembly fallbacks (390,408 bytes). The earlier one-function / 984-byte verified-coverage discrepancy remains unresolved.

## Next work

Continue with the next remaining arena assembly fallback, the Boxing initializer at `0x8006977C`, starting from the refreshed inventory. Keep new C/C++ explicitly labeled first draft and maintain the no-verification constraint.
