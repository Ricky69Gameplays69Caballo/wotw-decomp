# Whole-game checkpoint 252 — table-driven animation interpolation

The active objective remains decompiling the entire original Tom and Jerry: War of the Whiskers GameCube game. The attached goal prompt provides scope/workflow guidance and is distinct from the user's request.

Recovered `func_800D06B0` (180 bytes) as readable C. The routine advances a table-driven animation channel, resets its timer at the original threshold, advances and wraps the sample index, promotes the prior next sample to current, loads the next sample, and interpolates into the channel result field. Its candidate path composes the previously verified `__cvt_fp2unsigned` implementation as compiled C. Differential verification passed 1,450 pristine-DOL cases across timer threshold crossings, positive/negative/zero steps, count/index wrap, table lengths 1–64, interpolation fixtures and randomized finite values. It compares the full 0x30-byte channel state, unchanged sample table, stack/SDA/LR, saved GPR/FPR state and preserved CR.

The candidate is included in the original-source relocatable build. Build succeeded; full-game inventory refresh and 13-input reconciliation passed. Current inventory: 1,473/2,385 routines verified; 290,244 total verified bytes including SDK/runtime; 269,828/771,668 game-specific code bytes (34.9669%); 557 assembly fallbacks (469,876 bytes); 355 SDK/runtime functions (172,972 bytes). The build remains nonmatching; no boot/play validation is recorded. The whole-game objective remains incomplete.

## Evidence hashes

- `research/func_800D06B0_candidates.cpp`: `6997d2869d726a57c03b5755e6dce12166d2e0ad02fd464a047fc679d6f109cd`
- `research/func_800D06B0.ld`: `1cc8f7e8fee067d56fb18e3c58dd382081a9ad79133d1914855a219c52823b43`
- `tools/verify_func_800D06B0.py`: `c8a5d867113abfec967d3f30d9b7287fcbedd852938ac43aefe09688791d8e0d`
- `build/research/func-800D06B0-verification.json`: `f640c035ec79b7dc315ff2bbbcf5cac33d626218d834fb1ebb6890e8efc41a58`
- `build/research/func_800D06B0.elf`: `2f1ecbc4b904c9f5402fb273a799c76525cf60bc878850765af936e04eea2a3f`
- `build/research/cvt_fp2unsigned_candidates.o`: `169bd325946891866a80e47787197cb1b24ddac2853e4808cca6d8ed7dd0464f`
- `tools/build_original.py`: `3c3b0c226bf157f64c436fb9617987c54d59ee0377e790f260b571772b8a13e3`
- `tools/build_full_game_inventory.py`: `e51baf67da7ac558f364c77aa4e0d3a64abcc64cff94d48eaa54aac096aab5c`
- `build/original-build/original_recovered_all.o`: `d590fcdaeafbb73687eecc300bd22e6244606b144874bf5a6280a1acf571b04f`
- `build/original-build/original_build_manifest.json`: `7c88b35c9a802b4b9db8521872065df4e29b80fa2f4ca171f08388084eed18cb`
- `research/FULL_GAME_PROGRESS.json`: `b29edbdad9011e36784c4930e6f6b14652080db7dc8574f6b91ef451971abe9f`
- `research/MERGED_DECOMP_PROGRESS.json`: `acea341cb18b7041b0aa9cde1fb18d5b07934549ac8a93566d6cd9d3b21981b5`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: GTJE5L rev 0 SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Next work

Continue recovering the renderer constructor dependencies and the resource-format branches in `func_800C316C` and its caller `func_800BD8D0`, then continue across the remaining game systems and original DOL/data layout. The main 3,448-byte dispatcher remains assembly-backed; see `research/func_800C316C_resource_dispatch_map.md`.
