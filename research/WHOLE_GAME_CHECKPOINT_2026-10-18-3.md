# Whole-game decompilation checkpoint — 2026-10-18 follow-on

## Recovered routine

Implemented `MakeFootFallEffect__4CsfxUcUcb` at `0x80055F90` (880 bytes) in
`research/player_candidates.cpp`. The routine selects footstep effects using
the current arena, surface type, player state, and shadow/ground data, and can
issue the associated sound trigger. Its arena-specific effect selection and
position setup are registered in the player suite.

The dedicated differential test covers nine paths: arena 4 surface success
and rejection guards, arena 11 distance selection and alternate shadow effect,
arena 0 effect and sound, missing-shadow skip, a real flat-triangle shadow,
and the default arena effect. The full hash-bound player/environment report
passes with 674 functions and 1,184 comparisons against DOL
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. The frontend/audio report passes
with 177 functions / 15,920 calls; the engine report passes with 276 functions
/ 58,945 calls.

## Build and current inventory

`tools/build_original.py` succeeds and produces the 105-module relocatable
candidate object. This is not a matching DOL.

The fresh `tools/build_full_game_inventory.py` report accounts for 2,375
routines: 1,290 hash-validated verified routines (257,328 code bytes, of which
236,912 are game-specific; 30.70% of 771,668 game-code bytes), 54 unverified
source candidates (4,032 bytes), 676 assembly fallbacks (498,764 bytes), and
355 SDK/runtime routines (172,972 bytes). Axis A matching and full readable
whole-game recovery remain unfinished.

The regenerated, hash-validated count is 1,290, compared with 1,344 in the
preceding checkpoint. The inventory now explicitly lists 54 source routines
as candidates without current verification credit. This is an accounting
change, not evidence that source code was removed; investigate the older
reports before carrying their credit forward. Do not use the older total until
its report hashes and suite coverage are reconciled.

## Evidence hashes

| Artifact | SHA-256 |
| --- | --- |
| `research/player_candidates.cpp` | `e73add6747e1386231a12918acf7881f3b9771f1d7bf7b7be41fd72b339b584f` |
| `research/player.ld` | `0ce70a638ee41b3eed701816e9cfb4df07fe16c0815a79cf453027c4ba91220b` |
| `tools/verify_player.py` | `8a6af912d0648bfa92ced9530aa8fb31d416a0a21085af1bd8b4600e4d261c97` |
| `tools/player_verification_spans.json` | `f504355c44a610f69228f3ce636cdccaf5f2a4c968b8cdd4cbb9707e23b856f8` |
| `build/research/player-verification.json` | `731cebd6c0820f54a018296b5680e22e5e5dd5acb781e00edae4c37b75939420` |
| `build/research/player_candidates.elf` | `dc35f53a068d5155bbd229947705d5afe845dd97e3628f87d344151b951c5ee4` |
| `research/FULL_GAME_PROGRESS.json` | `7170f9559e5dc0fbe8457b46a83b199f2da9dc12d9a804d9404276e305811560` |
| `build/original-build/original_recovered_all.o` | `1a7bd2c6f9d2708f1552293a8d3c2c40d01c35ee520b2aeecc516ff420bb306e` |
| `build/original-build/original_build_manifest.json` | `9d84e6851528ccc9b4477f331906c9ad83375d52ad5f26edf7978e792eed32f7` |
| `BASELINE_MANIFEST.json` | `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` |

The baseline manifest was not edited. The original PC port remains read-only.

## Next work

Continue with a bounded routine from the remaining gameplay or main-loop
assembly, then add it to a hash-bound differential suite, integrate it into
the relocatable original-source bundle, and refresh the inventory. Audit the
54 unverified candidates and the prior 1,344-routine snapshot so coverage
claims use only current hash-valid evidence.
