# Whole-game decompilation checkpoint - 2026-10-18 Beach vtable helper verified

## Verified Beach vtable helper

The DOL vtable at `0x80191558` points to the 140-byte `func_800696EC` at `0x800696EC` from its slot at `0x801915AC`. Although the original assembly listing placed it after the renderer body, it is a separate virtual entry. Recovered it as C++ in `research/beach_event_candidates.cpp`, separated its boundary in `asm/SpecialEvents/SE_Beach.s`, and kept the following 4-byte return entry independently visible as an assembly fallback.

`tools/verify_beach_event_helper.py` passes 2,048 pristine-DOL comparisons over all 256 event-state byte values and eight player-status combinations. It compares the return value, full event object, record buffer, flag storage and restored stack. The position-copy inputs include signed zero and NaNs. The report is hash-bound to the DOL, candidate source, assembly, verifier, linker script and ELF. Inventory credits `func_800696EC` as verified (140 bytes).

## Beach state and renderer status

The 880-byte `func_80068FA8` C++ candidate remains explicitly unverified. Its partial verifier passes 19 comparisons: ordinary updates across six states, global reset, sound transition, camera-point creation/removal, and roster selection plus dependency arguments for roster counts 2, 3, 6, 15 and 255 with modulo wraparound. Character helper bodies and shared per-frame effectors are bypassed identically, so this is not complete behavioral verification.

The vtable-dispatched renderer `func_80069318` remains assembly at 980 bytes. Its call graph includes `func_80068190`, the Beach curve updater, `func_80068E7C`, the token installer, three geometry render submissions, two-player character animation/joint setup, lighting, and skinned-character submission. Recover this renderer next, beginning with its geometry submissions and state-dependent character loop.

The Beach curve verifier passes 2,580 cases; the token installer verifier passes 84 cases; the event helper verifier passes 2,048 cases. `tools/build_original.py` succeeds and the full inventory and reconciliation were refreshed. Inventory: 2,379 routines, 1,350 verified / 264,244 bytes (243,828 game-specific; 31.60%), 1 unverified source candidate / 880 bytes, 673 assembly fallbacks / 494,996 bytes, 355 SDK/runtime routines. The relocatable object is not a matching DOL. The baseline manifest is unchanged.

## Evidence hashes

- DOL SHA-1 / file SHA-256: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab` / `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Beach assembly / candidate source SHA-256: `73c62a7e8fd7d6d0c1833f6f56fef0f617ff78b96ae9c25bfd246e8250a5ddef` / `5b10c0e3cab3b8a6d2c6fe4ba55172e36ede4b478a50a25dd3b66670e249e39b`
- Event helper verifier / report: `a83fb061b43988a66421a2653dcf49901eaa14cbcc891ac63338df4055b68d8f` / `130ab6a244112294a99a17b64b7cf08d1b298f820ba888c796036fd76dec47e1`
- State verifier / partial report: `4eec1eafa11ae2ff4316215c137f8136e0249c6ad14a56cc1961625c038bc64e` / `21c2cd18618114f34b650b23a3bdb733b46d7d1002a90da550167929aa7fff8b`
- Curve verifier / report: `9bade59195a689e56b4de4733703ce617fe1562debfa13688d2e207248bd467f` / `776853f238150877a1b4ca214de1b3a719bd3a9d57dca39b754f567fffce8a13`
- Token verifier / report: `8c97ab33e384f9fc46898898fa3eca426ea37e43aa116f04cdf69b8d53d31d6b` / `32e0434bdb2a8ed7b6742293f5d86ba39fe1cb416701dfdb6073ae4bc414e7df`
- Inventory builder / full progress JSON: `9a24785b16c65891f73ce8e1f17bf9ac45de73a6aeb2f48618b6636b08f51b24` / `f073cb6fe587b865347e276ab6d7a7436f05a835e4a8684c15f23c544a553198`
- Build manifest / aggregate object: `cdfa45885ddb8ee41ace9c1dc5bffcd33ba91609ace91d356b2d5c17b96653e3` / `e989468af0bbfe2d39ec63bc89c7b6bd0c5eb19ae65129e6af507f62a38857f4`
- Reconciled progress JSON / Markdown: `14559d6f23dbce03b21ac7ad40f60e585952b26d125fd872ecec97fdf3db7fbc` / `2bc3007ffdbb262f0dace34d619268c54878d14ed36c6b76e9b20bedeec4291f`
- Baseline manifest SHA-256 unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed files in this increment

`research/beach_event_candidates.cpp`, `asm/SpecialEvents/SE_Beach.s`, `tools/verify_beach_event_helper.py`, `tools/build_full_game_inventory.py`, refreshed state/curve/token/helper reports, original-source build outputs, full and reconciled progress artifacts, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. No original assets were modified.

## Next work

Recover and behaviorally verify `func_80069318`, then continue beyond Beach into combat/player systems and battle lifecycle. Preserve both whole-binary matching and whole-game readable-source axes in all reporting.
