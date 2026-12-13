# `func_8004AFAC` first-draft control-flow notes

Status: **unverified static-analysis draft; not a complete C translation**  
Address/span: `0x8004AFAC–0x8004D7F0` (10,312 bytes)  
Assembly: `asm/text_0x800449d8.s`  
Existing path-level source: `research/player_combat_paths.cpp`

## Working interpretation

This is a per-player combat target and steering update. It considers the current collision/environment target, pending target data, active players, distances and object states. It retains target-selection timers and flags on the instance, prepares a vector for its caller, and updates per-player countdown data before returning. “Target”, “retry”, and “steering” describe observed data flow; several state fields and event names are still unknown.

## Recovered stages

The range list below combines existing path-level C++ slices with new static reading. Internal addresses are basic-block regions, not independent functions.

1. **Entry and initialization (`0x8004AFAC–0x8004B138`).** If both the current collision target and the owner’s pending target pointer are null, the routine zeros its output vector and exits through the common epilogue. Otherwise it initializes target-related state and decreases positive horizontal/vertical timers by one frame step.
2. **Environment-target eligibility and scan (`0x8004B138–0x8004B41C`).** Handles sentinel indices `0xC7` and `0x63`, checks an environment record’s target byte for ordinary indices, evaluates a match/player latch, classifies selected owner states, rolls scan timing, dispatches the environment manager’s target-data selector, and selects environment bounds/position data.
3. **Target distance, range, and route selection (`0x8004B41C–0x8004B734`).** Applies target flags and state gates, derives distance values for environment and player candidates, prepares a position query, evaluates the helper result and thresholds, then chooses a route. Some helper calls remain dependencies; see `player_combat_paths.cpp`.
4. **Target install/update (`0x8004B73C–0x8004B94C`).** Installs selected target information or fallback position data, calls the target-position update helper, and compares its result against the candidate vector.
5. **Refresh, stored-target counter, and target-state handling (`0x8004B94C–0x8004C898`).** Advances distance-refresh timers, rolls refresh/cooldown values, tests stored target index/counters, and routes selected paths to `func_8004D7F4` to reset AI delay timers. The `0x8004BDBC–0x8004C2CC` path updates a secondary timer at `+0x2D4`, then handles the `0xC7` target sentinel separately from ordinary environment indices. The sentinel path can sample/retain a target position in `+0x4C..+0x54` or construct an alternate point; ordinary object paths inspect object byte `+0x7B`, the `+0xAC` latch, and object-bomb status, then gate behavior on distance, state and player invulnerability. Some branches decay `+0x1C` or `+0x0C`, set packed route bits and dispatch the delay-reset helper. Most field names and constants are not yet identified.
6. **Retry and secondary timers (`0x8004C898–0x8004CC10`).** On the relevant packed route bit and target sentinel, a zero retry timer can trigger a percentage roll and frame-rate-scaled delay. Other branches mark route bits or reduce the timer. A second state byte is selected from the random threshold and secondary timer; state 7 has its own countdown/randomized delay. These values’ exact gameplay names are not known.
7. **Additional state gates (`0x8004CC10–0x8004D378`).** Several independent conditions inspect owner state, instance timers, carried-object weapon classification, environment type and a stored object pointer. They may set/clear bits in the two-word local route/result accumulator (`r28`/`r29`). A signed countdown at `+0x48` and another at `+0x13A` are decremented; under particular conditions the latter is reset to `0x14`. A stored object pointer at `+0x2DC` is validated with `func_8004577C` and can be cleared. For environment type `0x2F`, a timer at `+0x58` is rolled and a normalized XZ direction is adjusted toward a computed angle.
8. **Output vector and target smoothing (`0x8004D378–0x8004D730`).** Builds/normalizes a candidate vector, selects a magnitude threshold that depends on the observed path and carried-weapon classification, and either zeros the output vector or scales its horizontal/vertical components. Additional timers at `+0x2FC`, `+0x140/+0x144`, and `+0x148/+0x14C` track smoothed target changes. The output magnitude is capped, with a lower cap in owner state 2. Do not assign semantic names to these fields yet.
9. **Bookkeeping and return (`0x8004D730–0x8004D7F0`).** Writes the two local route/result words through a saved pointer; walks the active-player table and decrements nonzero per-player countdown bytes stored at `self + 0xB0 + playerIndex*8 + slot`; then decrements a positive signed timer at `+0x18` and returns.

The exact operations in the bookkeeping range now have an isolated C first draft, `Func8004AFACCountdownTail_Draft`, in `research/unverified_candidates.cpp`. It takes the output pointer, the two route words, the match-player table, and player count explicitly. `Func8004AFACObjectRouteGate_Draft` captures the narrower object-state route decision in `0x8004BFE4–0x8004C0A8`, including the state-latch and owner-state gates. Neither helper is wired into the enclosing stub; their helper boundaries and parameter sourcing still need reconciliation with the enclosing routine’s live registers and stack frame.

### Newly mapped branch: `0x8004C2DC–0x8004C418`

- Entry writes the constant at `lbl_800F4AE8` to instance `+0x0C`; a comparison against a value retained from the prior object-state branch may also decay instance `+0x20` by `lbl_800F4B20 / framesPerSecond`.
- The next decision combines instance `+0x8C`, the stack boolean at `r1+0x78`, and the current `+0x20` value. One exit sets route accumulator bit `0x4000`; the continuation sets the stack boolean at `r1+0x84`.
- If the owner’s halfword at `+0x873C` has bit `0x400`, the routine rolls `DUN_RandomNumber(0, 100)` and compares it to the signed byte at instance `+0x2F2`. It stores either the frame counter at `0x800FC962` or zero in the halfword at `+0x5C`.
- A positive signed `+0x5C` counter is decremented and returns to the shared gate. Otherwise it calls `func_8004D7F4` and ORs `0x20` and `0x40` into the high route word and `0x80` into the low word.
- I have not inferred what the stack flags or route bits mean. In particular, the compare at entry consumes a value established upstream, so this is not yet safe to isolate as a complete helper with a reliable parameter list.
- `Func8004AFACSecondaryTimerStatePath_Draft` in `research/unverified_candidates.cpp` now transcribes those direct effects, with the unresolved branch outcomes supplied explicitly. It remains disconnected from the enclosing stub; the caller must still recover the predicates and source each stack/register input.

### Newly mapped branch: `0x8004C5E0–0x8004C858`

- If `instance+0x300` and the owner’s pending-target pointer at `+0x87D8` are both nonzero, the routine measures horizontal XZ distance from the current position to one of eight points in table `0x801825BC`. When closer than `lbl_800F4B3C`, it increments the byte counter at `+0x130`, wrapping 8 to 0.
- In match state byte `match+0x5BD == 6`, owner state 56 or 57 enables the same distance/counter pattern using the second eight-point table at `0x8018261C` and counter `+0x131`.
- It then calls `func_8004A7C0(instance, stack+0x88, lbl_800F4B40)` to obtain a selection byte. Sentinel `0x63` clears instance byte `+0x40`. For a non-sentinel selection, a nonzero `+0x40` is preserved; zero enters a randomized transition.
- The transition consumes two `rand()` results and checks whether the selected environment object is a bomb. A bomb selects mode 2. Otherwise signed thresholds at `+0x2F1`, `+0x2E5`, and `+0x2E6` select mode 1, 2, or 3. Mode 1 also loads the FPS counter into float `+0x14`.
- Afterward, mode 2 plus owner target sentinel `0x63` writes `-1` to instance `+0x18`, sets bit 0 of the second route word, and calls `func_8004D7F4` (`0x8004C858–0x8004C898`).
- `Func8004AFACSelectionModeTransition_Draft` translates the mode-selection step from explicit selection/bomb/random inputs, while `Func8004AFACMode2SentinelDispatch_Draft` covers the sentinel dispatch. Neither includes the two proximity-counter scans or implements `func_8004A7C0`; both remain disconnected from the enclosing stub.

## Unresolved questions

- Exact field names and units, especially `+0x3C`, `+0x40/+0x41`, `+0x48`, `+0x58/+0x5A`, `+0x140..+0x154`, `+0x2CC`, `+0x2DC`, and `+0x2FC`.
- Meaning of the `r28`/`r29` bit accumulator and its consumer at the saved pointer written near `0x8004D738`.
- Full contracts for the environment selector, position query, player targeting, and object-validation helpers.
- Why record type `0x2F` uses a randomized angle update; whether it corresponds to a specific environment interaction.
- Whether all prior path-level slices compose correctly across the enclosing routine’s register/stack state.

Do not count this file as recovered/verified source. No verification was run for this draft.
