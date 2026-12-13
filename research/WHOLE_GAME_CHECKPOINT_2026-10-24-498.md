# Whole-game checkpoint 498 — environment rendering and player animation core

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified first-draft description for `RenderObjects__12CEnvironment` at `0x80033568` (2,880 bytes). It iterates up to 50 environment records, selects geometry by state, applies transforms/lighting/alpha, submits objects for rendering, and conditionally draws shadows. (The address is `0x80033568`; the prior checkpoint's shorthand `0x800333C8` was inaccurate.)
- Added first-draft descriptions for `StartNewAnim__11CPlayerAnimUc` (`0x80035480`, 3,936 bytes), `DoesAttackConnect__11CPlayerAnim` (`0x80036B48`, 3,068 bytes), and `Process__11CPlayerAnimfUlP5Vec3FP10PSR_MATRIX` (`0x80039848`, 7,260 bytes). These cover animation transitions/side effects, attack resolution and damage/object effects, and the per-frame player animation/gameplay update. Animation IDs, hit geometry, and many frame/state gates remain unresolved.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,482 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 254 unverified candidates (176,156 bytes); 242 assembly fallbacks (265,348 bytes).

## Next work

Continue with `func_8004AFAC` (`0x8004AFAC`, 10,312 bytes), currently the next assembly fallback in address order. Preserve the no-verification constraint.
