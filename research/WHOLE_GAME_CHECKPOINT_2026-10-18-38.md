# Whole-game decompilation checkpoint - 2026-10-18 Beach token installer verified

## Beach token installer

Corrected the recovered `func_80068F14` pointer field: the assembly reads `+0x34(r1)`, while its token buffer starts at `r1+8`, so the corresponding token field is `+0x2C`. `tools/verify_beach_token_installer.py` now passes 84 pristine-DOL comparisons. Fixtures exercise the real DOL initializer and GX token parser on empty and positive one-group paths, and compare the event object, parser state, output block and stack. Copy counts 0, 1, 2, 4, 15 and 255 cover the loop bounds. The positive fixture provides an existing parser output block, so the DOL allocator path is outside this function’s tested execution path. The routine is integrated into the original build and inventory as `RECONSTRUCTED_VERIFIED` (144 bytes).

The Beach curve verifier still passes 2,580 cases. The original-source build and progress reconciliation pass. Whole-game inventory is now 1,349 / 2,377 reconstructed-and-verified routines; 264,104 verified bytes total, 243,688 game-specific bytes / 31.58%; 673 assembly fallbacks / 496,016 bytes; 355 SDK/runtime routines / 172,972 bytes; zero unverified reconstructed candidates. These inventory figures are not full-game completion. The relocatable object is not a matching DOL. The baseline manifest remains unchanged.

## Beach event dispatch evidence

The DOL stores `func_80068FA8` at `0x80191584`, a slot in the Beach event vtable at `0x80191558`; `func_80069318` is another vtable slot at `0x8019159C`. This confirms indirect event dispatch for the 880-byte Beach state machine and the 1,124-byte renderer. The renderer directly calls the token installer at `0x80069378`. These two routines remain assembly fallbacks and are the next Beach targets, with the state machine first.

## Evidence hashes

- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; file SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Beach event assembly / vtable data: `c3d9fca81308249bc30eda89898ef6a64a98e9989ec3d258cc132ceee1339f00` / `98d991ee129aec416201bf0d0aa6b529ef57484ead7b38b41a4db4907871b868`
- Beach candidate source: `422a3c7f4acc89257879a162c1b16a7a984eeddb938888ed1b999c5f67f7033f`
- Curve verifier / report: `9bade59195a689e56b4de4733703ce617fe1562debfa13688d2e207248bd467f` / `39b2b6c66ac9c29f37fe1666bd752275a04ffcbbacf2484b417f93deb60dc71b`
- Token installer verifier / report: `8c97ab33e384f9fc46898898fa3eca426ea37e43aa116f04cdf69b8d53d31d6b` / `28e0924dd2b5c6388fe160dd2f0518b158bd38d07561ab5ae4a51efbefb8b046`
- Inventory builder: `4ec4ee593c7efe8a4afa4312f6a027220e707b84ea1118a85c5a207b4cca661c`
- Original build manifest / aggregate object: `25352535663ca18eb1081e130da7004c3b5b68ad65ca1453031f129610544cd9` / `83686c62652d972ac14e915d00d242b1cb8112e051cd4444628228240d9938d4`
- Full progress JSON / Markdown: `2a0f877cd5cbcb20615c45a60d4cb9c2e3132b38db3982268362775423ab476d` / `6d5b361d6af8f42d9421cba13e4bc32d420e1e37299a6489fa983d26390dff44`
- Reconciled progress JSON / Markdown: `97655ca075c234580e74b1d2196c6e6a7cc9a14577d7addd504c0af9fb354f23` / `c867aeccf6d660b60d9527c994c43aa90219f29478e9379b4d6218a5f9527a84`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed relative paths in this increment

`asm/SpecialEvents/SE_Beach.s`, `research/beach_event_candidates.cpp`, `tools/verify_beach_token_installer.py`, `tools/build_full_game_inventory.py`, `build/research/beach-event-curve-verification.json`, `build/research/beach-token-installer-verification.json`, original build outputs, full and reconciled progress artifacts, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. No original assets were modified.

## Next work

Recover the vtable-dispatched `func_80068FA8` state machine and verify its transitions using original camera/audio/random/character helpers where feasible. Then recover `func_80069318` and its renderer dependencies. Continue the full-game backlog across player/combat, battle lifecycle, frontend/audio/runtime, and matching/data layout. The overall objective remains active.
