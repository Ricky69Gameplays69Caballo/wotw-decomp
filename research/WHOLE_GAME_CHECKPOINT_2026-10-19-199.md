# Whole-Game Decompilation Checkpoint 199 — 2026-10-19

## Completed

Recovered the normal-animation attack-socket setup (`0x80036CFC–0x80036D34`, 56 bytes) and composed it with the 3D sphere-contact check into a continuous 184-byte execution path through `0x80036DB4`. The setup reads the active side byte, selects the corresponding three-float attack position, and copies the original punch-radius constant at `0x800F3EE0`. The composed path then compares the attack sphere against the selected target's body sphere, using the original vector-magnitude helper at `0x800037C0`.

The socket setup passed 576 comparisons across every byte selector, randomized player-record bytes, and IEEE-754 socket values. The composed path passed 2,202 pristine-DOL comparisons: 2,048 randomized finite fixtures, 90 contact-threshold neighbors across axes/sockets, and 64 float edge cases. The report compares the original `r8` contact flag and complete attacker, reference, and target memory. The isolated contact and combo-bypass path reports also remain current.

These are path-level recoveries. `DoesAttackConnect` remains assembly-backed as a whole; belly and carried-weapon setup, invulnerability, and subsequent reaction/damage branches remain outside the verified path. The 152-source original relocatable build succeeded; inventory refresh and 13-input reconciliation succeeded. No matching DOL or boot/play check was performed.

## Whole-game inventory

- Catalogued routines: 2,381
- Complete verified routines: 1,412 (276,172 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 255,756 / 771,668 bytes (33.1433%)
- Assembly fallback: 614 routines / 483,948 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original-source modules: 152
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest unchanged: SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to `BASELINE_MANIFEST.json`

- `research/player_attack_socket_path.cpp` and `.ld`
- `research/player_attack_socket_contact_path.cpp` and `.ld`
- `tools/verify_player_attack_socket_setup_path.py`
- `tools/verify_player_attack_socket_contact_path.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/player-attack-socket-setup-path-verification.json` and candidate ELF/object
- `build/research/player-attack-socket-contact-path-verification.json` and candidate ELF/object
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Evidence hashes

- `research/player_attack_socket_path.cpp`: `dd20347df0fabb357e567cd15b06ee3e807b7f50a2848353169203def6b97e1e`
- `research/player_attack_socket_path.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `tools/verify_player_attack_socket_setup_path.py`: `e7fb7e949fa2c1f202c07e7aeece080c64969bb5f4f9e4181cb5685cee35b7d9`
- `research/player_attack_contact_path.cpp`: `ce440d1acd4b49f2ea5f59653213cc28ea214280ad0d669b30b8579937ab6766`
- `research/player_attack_socket_contact_path.cpp`: `fe0222fb8abc410500c4372d09467352fc65e6ddca040deb30f591c784555c91`
- `tools/verify_player_attack_socket_contact_path.py`: `d5a760426158ec015d9ad05fe0ccc8b0ba7de1a289b0040b656751bf8dcb1c77`
- `tools/build_original.py`: `8b57604407611e5083c9a7781fd7993e586c9574741948c33b4a455957b2bbf7`
- `tools/build_full_game_inventory.py`: `e7bf7be2d0ebc5720aa0ddb796eeb71a2014afb59b016704e1c0bd065838f7a1`
- Socket setup report: `d29006d299d82982c8b7fe6459f4ba7b3603bc95ce36abbb0f155bed46475df7`
- Socket setup ELF: `5df3fb5e7dc19fbc4eeffd48c43e72b8fbecba43cc6483e021dfe19f2a36c6b1`
- Composed path report: `669945ec34cbcf549826e7e08123ec7ee36774181434e3dcb3925f043648cc89`
- Composed path ELF: `1e2d2d3b486761567ddfc1898c3dd5c9fbf4526f373760e94e2a6682f91161c5`
- `build/original-build/original_recovered_all.o`: `8a6665c842bf6113e330ccee97cc7e6013ea14966ad29884d1fb85d2e30dbba0`
- `build/original-build/original_build_manifest.json`: `654e6c3474e2a0ad7adfc67788300abc561f535ba6ddfce320c8a5a156cdd6ec`
- `research/FULL_GAME_PROGRESS.json`: `9127e1b09f89a1d3c7dbe6e158de84de4dca557eef2e54508b1e60fa2b58575c`
- `research/FULL_GAME_PROGRESS.md`: `00213c2c5310b8034b34d5abd627e16322ea0e8def793a72e11fdf38407c457c`
- `research/MERGED_DECOMP_PROGRESS.md`: `1f6ddc67643ab9ee880385e7f0f82a0b76c1f0798c17d21904c83c77b4dd741b`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Continue `DoesAttackConnect` through the belly and carried-weapon attack-center branches, then recover and compose invulnerability and reaction/damage paths with realistic original target/player fixtures. Preserve the distinct cases until the normal-animation, belly, and weapon paths are all behaviorally covered; only complete routine verification can promote the 3,068-byte parent function. Continue other high-impact whole-game systems as these branches unblock. Whole-game assignment remains in progress.
