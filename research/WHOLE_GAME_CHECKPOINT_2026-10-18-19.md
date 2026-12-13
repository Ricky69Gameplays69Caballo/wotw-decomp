# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-2 stage 1

## State-2 stage coverage complete for stages 0 through 5

Added readable C++ for stage 1 in `research/app_process_candidates.cpp`. It loads the match-screen resources from `game+0x90` using the original resource table at `0x800F0E90`, calls the match initialization helper using `game+0x514`, advances the frontend stage byte from 1 to 2, and joins the common frame tail.

The stage-1 DOL differential passes 18 cases across two frame masks, three selection bytes and three mode bytes. The full set of nine recorded APP_Process path segments now passes on the final source: common prefix 12; state 1 12; state-2 stage 0 4; stage 1 18; stages 2/3/4 54; stage 5 8; state 6 180; state 7 2,048; state 8 36. All service callees are return-only doubles where applicable, so their internals are outside the path claims.

All state-2 frontend stages 0 through 5 have now been translated and exercised. Remaining application states and the whole APP_Process function are still incomplete. The original-source build succeeded with 109 modules / 110 object artifacts. `original_recovered_all.o` is 1,616,440 bytes, SHA-256 `9d3f89b6572e0cd0cc4286684df7939aae6edc95b10cc78f4ee3de5fb4f5c418`; it is relocatable, not a matching DOL. Reconciliation passed.

The inventory remains 2,375 total functions, 1,342 verified functions / 263,236 code bytes, 242,820 / 771,668 game-specific bytes (31.47%), and 673 assembly fallbacks. These nine APP_Process path segments receive no function-count or byte-coverage credit. Baseline manifest remains unchanged at SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

Evidence hashes:

- Stage-1 report: `0a6fcf00144596303019824da53fe0a9915130402240f618b9f6ebf94fc99b73`
- Stage-0 report: `3af60de7709c1491a3d909c0d2cabae57a61a26d19f87e4f36004e810bbe197b`
- Stages-2/3/4 report: `653860c3707713d60ab7e70c988ad2b5bdeca0fc8a0ab8c9a0c6d6fbf6ad73d0`
- Candidate source: `b029b96839e464cee084c50c8e8c2111474aaaee84acbb4799b7c32786a86556`
- Stage-1 verifier: `d74ed3a2711a2906b67da98dbd3c1ca6b5d32a02e7c625632f9c105a89a13e08`
- Inventory JSON: `67251e78ccc8c37742c7d00373a6f22a0b5817f2f0fbaf4aa53cfe7e5cde091e`
- Inventory Markdown: `68da37ed0f1216220abfe3cd6d8d381da79a19599513c1102bbd50c28218976e`
- Reconciled progress hashes are unchanged from checkpoint 18: JSON `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`; Markdown `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`.

## Next work

Advance to the remaining top-level APP_Process states, starting with state 0 frontend readiness/loading, then state 3 match setup and the remaining gameplay/end states. Continue broader whole-game coverage after the enclosing function has been recovered. Both assignment completion axes remain unfinished.
