# Maps workspace integration

The primary PC port now loads all 13 original arenas from
`../maps-ai-workspace/wotwdecomp`. The integration preserves the newer primary
character animation, size, movement, jump, belly-flop, punch, berserk, HUD and
Win32 buffered-rendering code. The maps workspace remains a separate copy.

## Launch and controls

Open `QuickGame.cmd`, press Space from player selection, then U in the arena
picker to enable temporary access to all 13 cards. Arrows choose, Enter/A
confirms. Turning U off restores the original unlock and CPU eligibility rules;
it does not modify a save. The window's instruction footer includes this key.
Each arena also has a standalone `*Map.cmd` launcher in the primary repository.

| ID | Code | Arena | Standalone launcher |
| --- | --- | --- | --- |
| 0 | KT | A Fridge Too Far | KitchenMap.cmd |
| 1 | HH | Haunted Mouse | HauntedMap.cmd |
| 2 | SC | Scrap Valley | ScrapMap.cmd |
| 3 | SH | All Hands on Deck | ShipMap.cmd |
| 4 | CB | Cabin Fever | CabinMap.cmd |
| 5 | BQ | Medieval Menace | BanquetMap.cmd |
| 6 | BH | PAWS | BeachMap.cmd |
| 7 | SK | Towering Infernal | BuildingMap.cmd |
| 8 | LB | Franken-Tom | LabMap.cmd |
| 9 | WT | The Fast and the Furry-ous | WildWestMap.cmd |
| 10 | BX | Rumble in the Jungle | BoxingMap.cmd |
| 11 | MK | Market Menace | MarketMap.cmd |
| 12 | HL | Fire and Brimstone | HellMap.cmd |

F enters player control. WASD runs, Shift walks, Space jumps, a fresh second
Space performs the air jump, B performs the belly flop, and Y punches. G refills
the preview meter, Q activates berserk, Tab switches Tom/Jerry, P pauses, I
resets actors, H toggles the HUD. Arrows orbit, +/- zoom and R restores this
arena's camera. Backspace returns to the picker and releases the arena, pose
banks, cached world and HUD. Re-entry starts fresh instead of carrying pause,
berserk or hidden-HUD state from an earlier map.

## What was merged and corrected

- `arena_descriptors.cpp/.h`: explicit files, original arena IDs, mesh counts,
  preview floor/camera/spawn data and original OSD container names. CLI lookup
  accepts code, ID, title and launcher aliases without case sensitivity.
- `load_arena_map` and the generic arena CLI in `kitchen_map.cpp`: validated
  WKM2 exports and source CRC/size bindings, optional healthy-state containers,
  per-map actor placement and floor boundary. Existing kitchen APIs remain.
- The arena picker adapter, developer unlock and standalone launchers. The
  original level-selection routines keep their existing behavior; the explicit
  developer adapter temporarily bypasses CPU eligibility and restores packed
  roster bytes after the call.
- Original main/healthy GMFs and map exports for the twelve additional arenas.
  Existing kitchen assets matched the imported files and were preserved.
- Map export, inventory and beach verification tools. The original-reader
  tracing budget remains bounded, increased to ten million instructions for
  larger map containers such as the ship.
- Per-arena HUD exports and bindings. Each map reads its own original OSD
  artwork instead of inheriting the kitchen's fill images. The world cache still
  excludes the HUD, avoiding stale bars and accumulated alpha blending.

The imported automatic floor choices included scenery and upper structures.
The integration selects textured horizontal fighting surfaces and adapts camera
centers/spawns accordingly. In particular, Boxing now uses the ring at height
30 rather than ceiling scenery at height 131. Other corrected floor mesh IDs
include Scrap 122, Ship 312, Cabin 347, Banquet 5, Skyscraper 182, Lab 72,
Market 257 and Hell 17. Preview actor footprints and their separation are
checked in the loaded map; edge clearance was added to the Scrap spawn.

Cameras and spawns are **preview adaptations**, not recovered original camera
logic or original spawn tables. Movement uses projected floor boundaries and a
fixed contact height per actor. Slope following, original TEC collision,
elevated-platform traversal, water/sky/material passes, scenery animations,
hazards, damaged states and complete matches remain unfinished. Normal Tom/Jerry
unarmed combat damage/reactions and PC pause/music have since been connected;
see [COMBAT_INTEGRATION.md](COMBAT_INTEGRATION.md) and [GAME_AUDIO.md](GAME_AUDIO.md).
The current preview still spawns Tom and Jerry independently of the menu roster.

The import manifest and the previous primary sources/executable are saved under
`build/research/before-maps-merge`. The input maps workspace was not modified.
No source from its older player/combat implementation replaced the primary one.

## Validation

```powershell
$taskConfig=Get-Content tools/local/research-config.json -Raw | ConvertFrom-Json
& $taskConfig.python tools/verify_all_arenas.py --native-exe build/pc/wotw_core.exe
```

`build/pc/all-arenas-verification.json` binds the current executable, sources
and runtime assets. It checks each original DOL environment record, compares
all installed WKM2 bytes with fresh original-reader/geometry recovery, checks
native mesh/triangle/texture counts and renders every arena. It also compares
all 64 original HUD templates per arena and their container identities.

The suite runs 312 native control/HUD checks (24 per arena), tests malformed
maps at the actual expected loader paths with valid source files present,
tests all standalone launcher aliases, walks all 13 maps through Quick Game,
checks Back cleanup and unlock restoration, and exercises real Win32 U/select/
Back/HUD routing and representative map windows with resize/repaint checks.
Separate current-build regressions cover character scale, locomotion, jumps,
belly flop, punches, berserk, the HUD, Quick Game and independent kitchen/beach
texture pixels. The older exhaustive all-animation/full-project baseline is
historical; it is not relabeled as a current complete-game verification.

Native captures are `build/research/verify-<CODE>.png`, with a contact sheet at
`build/research/maps-import-contact.png`. Original geometry is retained even
where the current renderer's missing material passes remain visible.
