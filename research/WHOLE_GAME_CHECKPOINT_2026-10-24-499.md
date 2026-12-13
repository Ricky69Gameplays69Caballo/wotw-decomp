# Whole-game checkpoint 499 — AI target selection first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added a first-draft structural outline for `func_8004AFAC` (`0x8004AFAC`, 10,312 bytes) in `research/unverified_candidates.cpp` and registered its address in `research/unverified_candidates.ld`.
- The outline records the target-selection purpose from prior path-level recovery and describes the retry/cooldown handling in `0x8004C898–0x8004CC08`. Full control flow, field semantics, helper contracts, and a real C translation remain unfinished.
- Continued static reading through the return at `0x8004D7F0`, mapping conditional state/timer changes, object-pointer validation, the type-`0x2F` angle update, output-vector shaping, target-change smoothing, per-player countdown bookkeeping, and the shared epilogue. Detailed address-by-address notes are in `research/FUNC_8004AFAC_FIRST_DRAFT.md`; field semantics remain provisional.
- Added `Func8004AFACCountdownTail_Draft`, an isolated C translation of the tail’s output-word stores, per-player countdown decrements, and `+0x18` signed timer decrement. It is not wired into the enclosing stub and its explicit helper boundary is provisional. No verifier/build was run.
- Added `Func8004AFACObjectRouteGate_Draft` for the state-latch/object-kind gate at `0x8004BFE4–0x8004C0A8`, with original branch destinations, packed route bits, timer-reset and delay-reset dispatch decisions. Expanded the routine notes for the larger `0x8004BDBC–0x8004C2CC` target refresh/state path. Both remain unverified and the helper is not wired into the enclosing candidate.
- Mapped the following alternate state path (`0x8004C2DC–0x8004C418`): timer changes at `+0x0C/+0x20`, combined stack/state gates, owner bit `+0x873C & 0x400`, randomized `+0x5C` countdown, and the D7F4 route-bit update. Kept it as notes because its entry conditions depend on enclosing live values and stack booleans.
- Added `Func8004AFACSecondaryTimerStatePath_Draft`, a disconnected C transcription of the direct writes, countdown, delay-reset call, and route bits for that block. Unresolved predicates are explicit inputs. No verifier, compiler, build, or runtime was run.
- Mapped `0x8004C5E0–0x8004C858`: two conditional eight-point proximity counters, the `func_8004A7C0` selection call, and a randomized mode transition with bomb override. Added disconnected drafts `Func8004AFACSelectionModeTransition_Draft` and `Func8004AFACMode2SentinelDispatch_Draft` for the mode selection and following sentinel-triggered D7F4 call. Exact meanings of the counters/modes and upstream contracts remain unresolved; no verification/build was run.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run, as requested.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run, as requested.

## Inventory snapshot

2,482 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 255 unverified candidates (186,468 bytes); 241 assembly fallbacks (255,036 bytes).

## Next work

Continue recovering `func_8004AFAC` from its remaining assembly and existing path notes. Treat this outline as unverified and incomplete; do not run verification unless the user explicitly changes that constraint.
