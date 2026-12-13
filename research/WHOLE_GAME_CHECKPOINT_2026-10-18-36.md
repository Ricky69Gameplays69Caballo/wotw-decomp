# Whole-game decompilation checkpoint - 2026-10-18 Beach event curve

## Beach special-event curve routine

Replaced the 560-byte assembly implementation of `func_80068444` at DOL `0x80068444` with readable state-driven C++ in `research/beach_event_candidates.cpp`. It handles six Beach event states, reads the original DOL curve/constants, computes the frame-dependent outputs at event offsets `+0x3F34` and `+0x4664`, and preserves the original fused multiply-add operations with a single explicit PowerPC `fmadds` helper. The assembly body was removed from `asm/SpecialEvents/SE_Beach.s`, so the original build resolves its existing call site to the C++ definition without a duplicate symbol.

`tools/verify_beach_event_curve.py` passes 2,580 original-DOL comparisons. It exercises direct and transformed table indices, both sides of the state-1 179/180 boundary, invalid states, both output fields, the rest of the event object, and stack restoration. The original curve table/constants execute in both runs; no game logic is stubbed. The verifier binds the DOL, source, remaining assembly unit, verifier, linker script and compiled PPC ELF/object hashes.

The 560-byte source is included in the original-source build and inventory. The inventory builder now retains a verified routine span when its assembly definition has been removed to avoid duplicate symbols. The 110-module original-source build succeeds and progress reconciliation passes. This is a relocatable object, not a matching DOL. Whole-game inventory is now 1,348 / 2,375 verified routines; 243,544 / 771,668 game-specific code bytes (31.56%); 672 assembly fallbacks / 496,164 bytes; 355 SDK/runtime routines /172,972 bytes; zero unverified reconstructed candidates. Axis A remains unfinished; broad readable recovery and full-game behavioral validation also remain incomplete.

Evidence hashes:

- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; file SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Beach curve report: `11e86a3d27e09b0ca198256864b685ca3991bf0e15cd7b01806c1a0d6d679b67`
- Verifier: `9bade59195a689e56b4de4733703ce617fe1562debfa13688d2e207248bd467f`
- Candidate source: `d575a0a4a6ea9e05077ba944637f7316519a67f3256c34aadff2fe138e785799`
- Remaining Beach assembly unit: `b049f335f43514e194ea0893103589ebaf3a6503280dce2ae68df37580f6d815`
- Inventory builder: `086cde39183d1c1358cf7101dcf4ec371a0ebb083bfbbadfe25c2a77bed9c309`
- Original build list: `c4f111fe713af996ccb36a9ec33ab814ae435a787d1324aeccf8b23ea4823dda`
- Candidate PPC ELF / object: `f1926bec013f2790886ba6ee6177393f3e788a17ff7d6a845954a26870559315` / `de598ccac7ecd31ab419305f2af73a4464119eb3e99127fd0ac918fc25572d28`
- Original-source aggregate object: `eba16458f539fd56d6e85fe6445c83adb8258e9094835631319a6d161bf1c976`
- Full progress JSON / Markdown: `bcee25d4000308f9ab7c6145bbee70d70bc459fb41a66a80966667a0d18a6832` / `928f7caf8d7f71541c0f1dbcfa8e15fa92888fa03fe1b6216bce208542fba5f3`
- Reconciled progress JSON / Markdown: `e72e5e048e3c5501e80e22f0143dae67ffdd020f256d4abfad6d23b764db68ed` / `f4d6d88545ce0d7222d60d0cfe43530ec048a1342cda1c928e4c65d4cdc24acb`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Relative paths changed in this increment: `asm/SpecialEvents/SE_Beach.s`, `research/beach_event_candidates.cpp`, `tools/verify_beach_event_curve.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`, `build/research/beach-event-curve-verification.json`, the candidate ELF/object/linker script, the original build output/manifest, full and reconciled progress artifacts, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. No original assets were modified.

## Next work

Continue original arena-event recovery in `asm/SpecialEvents/SE_Beach.s` and the player/combat execution path. The next Beach function worth mapping is `func_80068F14` (2,152 bytes); trace its callers and table/resource dependencies before selecting a bounded, high-impact implementation. Keep the broader whole-game backlog active across engine, player/combat, battle lifecycle, frontend, audio, SDK/runtime, and matching/data layout.
