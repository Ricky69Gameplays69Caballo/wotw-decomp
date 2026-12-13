# Whole-Game Decompilation Checkpoint 205 — 2026-10-19

## Completed

Recovered and integrated `func_800C2244` (116 bytes), the audio DMA padded-block scanner, in `research/audio_block_scan_candidates.cpp`. It selects the alternating active buffer and returns the end offset of the last aligned frame whose two-byte marker is nonzero, preserving the input DVD byte count for an empty block.

Differential verification passed 8,451 pristine-DOL whole-function cases. Coverage exhausts all 4,095 aligned frame positions in each DMA slot, plus slot precedence, malformed markers, empty blocks and randomized cases. Return values, global and buffer immutability, stack/SDA and callee-saved registers were checked. The original-source relocatable build succeeded, the inventory refreshed, and reconciliation passed all 13 inputs.

## Whole-game inventory

- Catalogued routines: 2,381
- Complete verified routines: 1,417 (276,904 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 256,488 / 771,668 bytes (33.2381%)
- Assembly fallback: 609 routines / 483,216 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original-source modules: 158
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Source build status: success; relocatable object is not a matching DOL.

## Evidence hashes

- `research/audio_block_scan_candidates.cpp`: `4a708fc7c7bec7d58e92991b4ddbc5445c56ef258936134a98a1eccf4b869b03`
- `research/audio_block_scan_candidate.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `tools/verify_audio_block_scan.py`: `cd182cb76582dc82800b6bd13c32f52158d6b520f204424a47aa560983d40ba5`
- `tools/build_original.py`: `ec4cef2ed574e4fb611c7da23de048693b666f48e38faed6e88777a387c89e37`
- `tools/build_full_game_inventory.py`: `7e6696417bdd0cb89d82dc98f0a5b8fe7b511d93d607fd67b55dbbd3fae65452`
- `research/GAME_AUDIO.md`: `1ad86354ca3b8dfc44b375c3d03413c35285e86271b064bb9981adf510e6fbf4`
- `build/research/audio-block-scan-verification.json`: `4ff4d21bf658428b4972ac714fb9c4210339ace830a7bda92800fb97c7d61ad3`
- `build/original-build/original_build_manifest.json`: `8f121af57b93f454eb2304b9aa9c51e0b1b121fe3a2dbcf3fdb0b3d5035821f3`
- `research/FULL_GAME_PROGRESS.json`: `00ce14ab6ca31e44542f73f3ede1cfad8d497c117623c6c505a03196b40f7fc1`
- `research/FULL_GAME_PROGRESS.md`: `555acf0bd9a390df52de1f60a25ac1831cbc2767cec3c0cfa6d5803e90b3341f`
- `research/MERGED_DECOMP_PROGRESS.json`: `e683591b0fe129cdd0a00f6324d815eebd053333b2d46b7ba644c3b592a7dea5`
- `research/MERGED_DECOMP_PROGRESS.md`: `5f4f97a9b716c0d5261771874019c5dd17eb2c0c1e2f9aa12f6b91ac69e61b7b`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`


## Next work

Recover the adjacent stereo split and ARQ DMA submission path at `0x800C1FE0`, while separating and verifying its local callbacks at `0x800C2134` and `0x800C2138`; its current assembly span includes those callback bodies. Continue audio stream/cue callers, then return to `DoesAttackConnect` reaction, damage and event paths and maintain broad gameplay, engine, frontend, arena, scene/rendering, SDK/runtime and matching-layout coverage. Whole-game decompilation remains in progress; no boot/play validation was performed.
