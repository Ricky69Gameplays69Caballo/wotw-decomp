# Whole-game checkpoint 246 — renderer resource release chain

The user's active objective remains decompiling the entire original Tom and Jerry: War of the Whiskers GameCube game. The attached goal prompt and `FULL_GAME_TASK.txt` define the scope and verification workflow; this checkpoint records progress on that request and does not narrow it.

Recovered `func_800C454C` (88 bytes) as readable C. Its 35-case pristine-DOL differential compares null record/resource gates, all three cleanup call arguments/order, the recorded resource state, record bytes, saved GPR/FPR state, stack and nonvolatile CR. The three downstream audio/render operations are intercepted at matching call boundaries.

Recovered `func_800C3EE4` (444 bytes) as readable C and composed `func_800C454C` as compiled C in the candidate path. The 72-case pristine-DOL suite exercises the global and key-lookup gates, registry busy state, renderer-table identity hit/miss, primary and secondary handle state branches, and randomized state combinations. It compares ordered logger/audio/render cleanup calls; complete registry, renderer table, handle-state map, renderer records, key table and resource memory; and saved ABI state. `func_800C4C84` executes from the pristine DOL. Logging and lower-level audio/render side effects are intercepted identically.

Both routines are included in the original-source build and hash-bound inventory. Original-source relocatable build succeeded; inventory refresh and 13-input reconciliation succeeded. Current inventory: 1,468/2,385 functions verified; 289,212 total verified bytes including SDK/runtime; 268,796/771,668 game-specific bytes (34.8331%); 562 assembly fallbacks (470,908 bytes); 355 SDK/runtime functions (172,972 bytes). The DOL remains nonmatching and no boot/play validation was performed. Whole-game decompilation and matching-build work remain incomplete.

## Evidence hashes

- `research/func_800C3EE4_candidates.cpp`: `6e4d11cb299b1ef72e9eacea614501d4348081632ebb260b10bad323ee3655de`
- `research/func_800C3EE4_candidates.ld`: `9ec435981363c7be318e955d19ed732f9d5d8442c863aeded791271b3d198382`
- `tools/verify_func_800C3EE4.py`: `8db4c3044d646eb168aa2afb344f29671aab0deca4a6c6b47ea2c203645a5931`
- `build/research/func-800C3EE4-verification.json`: `25d4ef82335ba29fb1e4e39d29a8046780e379c0087457fe432fa4d63ee84b70`
- `research/func_800C454C_candidates.cpp`: `6777427f1ad1e9a2e5b48ff934f5b89e72a36e5b1ab38838333c8fce1d3d0dc5`
- `research/func_800C454C_candidates.ld`: `ae14a53a8e7a60833e397b42dc33db899246c0b67a0cdcd3f793784d7dcb0f81`
- `tools/verify_func_800C454C.py`: `bb2844844eef1ca876b28462a47218f817fbb493c97c927918233941b52c49e8`
- `build/research/func-800C454C-verification.json`: `ac2730ed331107c4c55d63a59f4d92542e4f11ecec0a7de7d7337191b2a2142b`
- `tools/build_original.py`: `ead60729029d1d82767f243b99e1415f870a3bff98ac870b50a520e5527d9df1`
- `tools/build_full_game_inventory.py`: `45dc70fdce7eec98639a055f5bfa9c1345b33f6f92f367a7508f136abc105280`
- `build/original-build/original_recovered_all.o`: `87ee596668db89215b092502bc432e69e8ee8ff7e70dc6ab2ae154042428a16c`
- `build/original-build/original_build_manifest.json`: `bd663b81449df17fbc089e02ecafea764be6f7508b8e3535290a058b64681685`
- `research/FULL_GAME_PROGRESS.json`: `c35cb45170a4638ecb8b936715d7e2a395dd00543ad1e8288d011e5f0b2213a1`
- `research/MERGED_DECOMP_PROGRESS.json`: `fb0e81e37fbbc04aa9eb912970a3a59df60735a8982eeb89edc71bfb77f6b75f`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol`: GTJE5L rev 0 SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Next work

Continue the resource-format dispatch path in `func_800C316C` and its `func_800BD8D0` caller using the newly recovered renderer cleanup chain. Keep the 3,448-byte dispatcher assembly-backed until readable branches are recovered and behaviorally checked. Continue across other game systems and original DOL/data-layout recovery; do not treat this renderer subsystem milestone as completion.
