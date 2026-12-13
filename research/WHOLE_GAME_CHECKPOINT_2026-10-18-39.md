# Whole-game decompilation checkpoint - 2026-10-18 Beach state candidate

## Beach state machine progress

Recovered a readable C++ candidate for `func_80068FA8` (DOL `0x80068FA8`, 880 bytes), the vtable-dispatched Beach event timer. It expresses all six timed phases, the global reset precondition, camera point setup/removal, sound trigger calls, roster selection, character initialization/configuration and start-transform reversal. External engine routines remain direct calls into the original DOL.

`tools/verify_beach_state.py` passes 15 differential cases across all six states. Coverage includes ordinary updates, the global reset precondition, phase-1 sound transition with the original safe-clear bank fixture, phase-0 camera-point creation, phase-4 camera-point removal, and phase-2 character selection plus dependency call arguments. It compares the full event, camera and audio objects and restored stack pointer. The three shared per-frame effectors and character helper bodies are bypassed identically; state-2 helper behavior and broader RNG/resource behavior remain outside the verified scope. The inventory therefore records this candidate as `RECONSTRUCTED_UNVERIFIED` (880 bytes), not as verified recovery.

The Beach curve verifier passes 2,580 cases and the token installer verifier passes 84 cases against the same current source/assembly hashes. The full original-source relocatable build succeeds with the candidate in the bundle. It is not a matching DOL. Full inventory: 2,377 routines, 1,349 verified / 264,104 bytes (243,688 game-specific; 31.58%); 1 unverified source candidate / 880 bytes; 672 assembly fallbacks / 495,136 bytes; 355 SDK/runtime routines. Baseline manifest is unchanged.

## Evidence hashes

- DOL SHA-1 / file SHA-256: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab` / `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Beach assembly / candidate source SHA-256: `442a2164f856a6c820ef8fd52cf1f9ecbe256a9a5b238e19984397e6445fe3e1` / `6660e319dbce1b2d511de175a7f6a755f5fedb13042e1e488e3cc87082576935`
- State verifier / partial report SHA-256: `1a50e5671ea009cc34f4830af37dc8c1914b77afcee0c36b3eea36ea590a9722` / `5b617ebc1b3e49597e0dcb743e095da1eddc0101c32c728b3053e33bb7e3062b`
- Curve verifier / report SHA-256: `9bade59195a689e56b4de4733703ce617fe1562debfa13688d2e207248bd467f` / `6d2f8a0b55dd4ab8a403fcf58d2083b5d0fbefba0bc993ed2cdcf8affcf82631`
- Token verifier / report SHA-256: `8c97ab33e384f9fc46898898fa3eca426ea37e43aa116f04cdf69b8d53d31d6b` / `e8870b77e82678e2c4d6e8a4109f047792319fd13682e5ed5e821a274e11165f`
- Inventory builder / full progress JSON SHA-256: `66c9b026a223e778e9bd1027a957e3b2416b580d1e01c7bfc0e86d3299fb5c21` / `a2fbd57e9c50a5d1c0619766558784a78918337f041975ac8cfd1a1181f9eb3e`
- Original build manifest / aggregate object SHA-256: `fcc267a95c57bf9286c8ee6786d5464583932428f964c33e70dee1f481a91d9e` / `4820cb2dc7856ec0b3cc6482a512a54c4c8f11654a514ecbb1c04b892504cb28`
- Reconciled progress JSON / Markdown SHA-256: `8fdc0ad79d97a90d845212f5bea81fc3516df76fa38dadf73af343a171ef012a` / `a21655f30508528e70021f2ba53bb4e883109015f95615ca6126cb791201ef0c`
- Baseline manifest SHA-256 unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed files in this increment

`research/beach_event_candidates.cpp`, `asm/SpecialEvents/SE_Beach.s`, `tools/verify_beach_state.py`, `tools/build_full_game_inventory.py`, the state/curve/token verification reports, full and reconciled progress reports, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. Original assets were not modified.

## Next work

Complete differential fixtures for the sound and camera boundaries, then the state-2 roster/character path and periodic reset. Continue recovering the 1,124-byte Beach renderer and its dependencies. The whole-game assignment remains active across player/combat, battle lifecycle, frontend/audio/runtime and build/data layout.
