# Whole-game decompilation checkpoint - 2026-10-18 Beach token installer and boundaries

## Recovered slice and symbol boundaries

Identified three neighboring entries in `asm/SpecialEvents/SE_Beach.s`: `func_80068F14` is a 144-byte geometry-token installer; `func_80068FA8` is an 880-byte event state machine; `func_80069318` is a 1,124-byte render routine. The latter two have separate stack frames. Direct DOL branch scanning confirms the render routine calls `func_80068F14` at `0x80069378`; no direct branch to the other entries was found, consistent with their event/vtable dispatch.

Added readable C++ for `func_80068F14` to `research/beach_event_candidates.cpp`, retaining the original DOL token initializer and iterator as dependencies. `tools/verify_beach_token_installer.py` compares the candidate and pristine DOL on 12 empty-model-token fixtures. This covers the iterator's immediate-end path only: the positive token iteration and byte-copy loop are not reached, so the candidate is explicitly `RECONSTRUCTED_UNVERIFIED` and receives no verified progress credit. Its report records this limitation.

The inventory now keeps the three entry spans separate and retains the source-only 144-byte helper as unverified. The existing Beach curve verifier was rerun after the assembly source changed; all 2,580 cases still pass. The original-source build succeeds and reconciliation passes. The DOL baseline manifest is unchanged.

## Current whole-game progress

Inventory: 2,377 functions; 1,348 reconstructed-and-verified functions (263,960 bytes total, 243,544 game-specific bytes / 31.56%); 1 unverified reconstructed candidate (144 bytes); 673 assembly fallbacks (496,016 bytes); 355 SDK/runtime functions (172,972 bytes). These are inventory measures, not whole-game completion. The relocatable object is not a matching DOL. Both full readable recovery and Axis A remain incomplete.

## Evidence hashes

- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; file SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Beach assembly: `c3d9fca81308249bc30eda89898ef6a64a98e9989ec3d258cc132ceee1339f00`
- Candidate source: `e2f0d42b5fa002313b2958216965ad1012553444d1c516099b68c1f31a7f5f04`
- Curve verifier / report: `9bade59195a689e56b4de4733703ce617fe1562debfa13688d2e207248bd467f` / `45843ccc9de668caa656dadcc524c28cb3a81fba6078b0c4fa2f6187421762e0`
- Token installer verifier / partial report: `28697c7a8011e4c9fae0d8aa77940f86bc42c50002fa4b6502e7eabed5584dc8` / `7d58e58b5dd906be06eb9b94785cad20455bed03ae7a3683bde86163a16a38b7`
- Inventory builder: `439e99c2f74336184026bf590eec3dc813b7f200f17d4640bb3bf10c25c5caed`
- Original build manifest / aggregate object: `e5dac53937217ecd0df0c2d007d3d7de1061aa1a6eceabb2229f64a72c314453` / `ef828450e2f2dc31e1ecc4df20356b600e7f2d3801003756c532f5abe42bb881`
- Full progress JSON / Markdown: `3e21f207c86932ad21d11d9602ffe9f515a5e9ac33b6020a28a0b052b79f7329` / `99a405eb337de03ef1c953bc21ca4cf9b9ced41a32f558c14d1911779d542dc8`
- Reconciled progress JSON / Markdown: `038673f6ada04d689b02bba538fc789ff1acbf3dfb5d6e4d3953d7af59d49275` / `372f0672940f77040504205c44b0654db51aea3e5c95f5e4b9499b2d0a4bed5b`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Continue Beach-event recovery by finding a fixture or real resource path that reaches positive token iteration without stubbing allocator or parser behavior, then complete and verify the installer or keep the partial status. Recover the 880-byte event state machine and 1,124-byte render path from their own entries. Continue broad player/combat, battle lifecycle, and other game subsystems; preserve the overall whole-game objective and keep source matching/build-layout work active.
