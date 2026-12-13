# Original Arenas: Implementation Progress

This document tracks the recovery, verification, native 3D implementation, and integration of the original arenas for **Tom and Jerry in War of the Whiskers** (GameCube USA revision 0).

## Arena Inventory (All 13 Selectable Arenas) — Complete

Imported into the primary port on 2026-10-14. See [MAPS_INTEGRATION.md](MAPS_INTEGRATION.md) for current controls, verification, corrected preview floor/camera/spawn data and limitations. The source maps workspace remains separate.

All 13 arenas have been extracted from the original RVZ disc, parsed using the original DOL GMF reader on Unicorn PPC, exported into validated native 3D `WKM2` binaries, registered in `ArenaDescriptor`, and verified in native 3D rendering with Tom and Jerry!

| ID | Code | Menu Card Title | Localized Name (ID) | Disc Directory | Primary Container | Healthy Container | Total Meshes | Textures | Triangles | Status |
|:---|:---:|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| 0 | `KT` | A FRIDGE TOO FAR | THE KITCHEN (160) | `GFX/KITCHEN` | `KITCHEN.gmf` | `healthy.gmf` | 278 | 104 | 16,341 | **Verified Native 3D Room** |
| 1 | `HH` | HAUNTED MOUSE | THE HAUNTED HOUSE (165) | `GFX/HAUNTED` | `HAUNTED.gmf` | `healthy.gmf` | 163 | 92 | 10,873 | **Verified Native 3D Room** |
| 2 | `SC` | SCRAP VALLEY | THE SCRAPYARD (163) | `GFX/SCRAP` | `SCRAP.gmf` | `healthy.gmf` | 160 | 161 | 18,844 | **Verified Native 3D Room** |
| 3 | `SH` | ALL HANDS ON DECK | THE SHIP (162) | `GFX/SHIP` | `SHIP.gmf` | `healthy.gmf` | 389 | 146 | 16,426 | **Verified Native 3D Room** |
| 4 | `CB` | CABIN FEVER | THE CABIN (164) | `GFX/CABIN` | `CABIN.gmf` | `healthy.gmf` | 371 | 63 | 21,608 | **Verified Native 3D Room** |
| 5 | `BQ` | MEDIEVAL MENACE | THE BANQUET HALL (166) | `GFX/BANQUET` | `BANQUET.gmf` | `health.gmf` | 132 | 140 | 16,049 | **Verified Native 3D Room** |
| 6 | `BH` | PAWS | THE BEACH (161) | `GFX/ISLAND` | `BEACH.gmf` | `healthy.gmf` | 388 | 163 | 15,839 | **Verified Native 3D Room** |
| 7 | `SK` | TOWERING INFERNAL | THE SKYSCRAPER (168) | `GFX/BUILDING` | `SKY.gmf` | `healthy.gmf` | 232 | 94 | 10,798 | **Verified Native 3D Room** |
| 8 | `LB` | FRANKEN-TOM | THE LAB (171) | `GFX/LAB` | `LAB.gmf` | `healthy.gmf` | 155 | 149 | 15,535 | **Verified Native 3D Room** |
| 9 | `WT` | THE FAST AND THE FURRY-OUS | THE WILD WEST (167) | `GFX/WILDWEST` | `WEST.gmf` | `healthy.gmf` | 178 | 173 | 15,278 | **Verified Native 3D Room** |
| 10 | `BX` | RUMBLE IN THE JUNGLE | THE BOXING RING (170) | `GFX/BOXING` | `BOXING.gmf` | *(none)* | 58 | 102 | 15,232 | **Verified Native 3D Room** |
| 11 | `MK` | MARKET MENACE | THE MARKETPLACE (172) | `GFX/MARKET` | `MARKET.gmf` | `healthy.gmf` | 298 | 173 | 22,029 | **Verified Native 3D Room** |
| 12 | `HL` | FIRE AND BRIMSTONE | HELL (169) | `GFX/HELL` | `HELL.gmf` | *(none)* | 79 | 26 | 17,124 | **Verified Native 3D Room** |

---

## 3D Map Exporter and Technical Architecture

- **Unified Exporter**: `tools/export_arenas.py` parses any or all arenas, combines main room geometry with healthy object geometry, and generates the `WKM2` binary map format.
- **Strict Format & Safety Checks**:
  - Magic `WKM2`
  - Source container file size & CRC32 verification (rejects modified or corrupt source files)
  - Texture format and dimension limits (CMPR 14, RGBA8 6, C8 9, powers of two)
  - Vertex coordinate finite bounds checking ($|X|, |Y|, |Z| \le 10,000$, $|U|, |V| \le 32$)
  - Triangle count and mesh count bounds
- **C++ Engine Descriptor Registry**:
  - `port/arena_descriptors.cpp` registers all 13 arenas with their respective total mesh count, floor mesh ID, default camera coordinates (yaw, elevation, distance, center X/Y/Z), and character spawn positions.
  - `load_arena_map` in `port/kitchen_map.cpp` seamlessly loads any arena binary on demand.
  - Characters (Tom & Jerry) spawn at adapted, checked preview positions with their respective idle animations, camera orbits, and locomotion/airborne action controls.
- **Quick Game Level Picker Integration**:
  - Press `U` during level selection to toggle the developer unlock, exposing all 13 illustrated arena cards.
  - Selecting any arena immediately transitions into that arena's native 3D room.
  - Pressing `Back` (B or Backspace) safely exits the 3D room back to level selection with full memory cleanup, maintaining selection state.

---

## Individual Launchers

Standalone double-click `.cmd` launchers are provided in the repository root for every arena:
- `KitchenMap.cmd` (Kitchen)
- `HauntedMap.cmd` (Haunted House)
- `ScrapMap.cmd` (Scrapyard)
- `ShipMap.cmd` (The Ship)
- `CabinMap.cmd` (The Cabin)
- `BanquetMap.cmd` (Banquet Hall)
- `BeachMap.cmd` (Beach / PAWS)
- `BuildingMap.cmd` (Skyscraper)
- `LabMap.cmd` (The Lab)
- `WildWestMap.cmd` (Wild West)
- `BoxingMap.cmd` (Boxing Ring)
- `MarketMap.cmd` (Marketplace)
- `HellMap.cmd` (Hell)
- `QuickGame.cmd` (Full Quick Game roster, level selector, and 3D play)

---

## Verification Suite

- `tools/verify_all_arenas.py`: Validates all 13 map binaries, verifies exact mesh/texture/triangle counts against the native engine, renders 1280x656 snapshots, and tests corrupt map rejection.
- Current integration validation uses `tools/verify_all_arenas.py` plus the focused player/HUD/Quick Game and kitchen/beach regressions. Older full-project results from the maps workspace are historical. Full collision, slope following, hazards, scenery animation, destruction and complete matches remain unfinished.
