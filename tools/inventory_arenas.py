"""Recover complete inventory of all 13 original arenas from DOL and disc."""
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from export_level_art import LEVEL_CODES

ROOT = Path(__file__).resolve().parents[1]
dol = Dol(ROOT / "baserom.dol")

NAME_IDS = (160, 165, 163, 162, 164, 166, 161, 168, 171, 167, 170, 172, 169)

# English card titles from LEVEL.gmf title meshes
ENGLISH_TITLES = {
    "KT": "A FRIDGE TOO FAR",
    "HH": "HAUNTED MOUSE",
    "SC": "SCRAP VALLEY",
    "SH": "ALL HANDS ON DECK",
    "CB": "CABIN FEVER",
    "BQ": "MEDIEVAL MENACE",
    "BH": "PAWS",
    "SK": "TOWERING INFERNAL",
    "LB": "FRANKEN-TOM",
    "WT": "THE FAST AND THE FURRY-OUS",
    "BX": "RUMBLE IN THE JUNGLE",
    "MK": "MARKET MENACE",
    "HL": "FIRE AND BRIMSTONE"
}

def read_str(addr):
    s = bytearray()
    while True:
        try: b = dol.read(addr, 1)[0]
        except: break
        if b == 0: break
        s.append(b)
        addr += 1
    return s.decode("latin1", errors="replace")

disc_files = ROOT / "game/files.txt"
all_disc_files = disc_files.read_text(encoding="utf-8").splitlines() if disc_files.exists() else []

inventory = []

for i in range(13):
    code = LEVEL_CODES[i]
    name_id = NAME_IDS[i]
    loc_name = read_str(0x8010d139 + name_id * 255)
    tec_path = read_str(0x8010CFF0 + i * 25)
    
    # Environment record pointer
    env_ptr = struct.unpack(">I", dol.read(0x801752D4 + i * 4, 4))[0]
    containers = []
    c_labels = ["main", "main_anim", "healthy", "healthy_anim", "damaged", "damaged_anim", "objects", "objects_anim"]
    if env_ptr != 0:
        c_ptrs = struct.unpack(">8I", dol.read(env_ptr, 32))
        for lbl, ptr in zip(c_labels, c_ptrs):
            if ptr != 0:
                p_str = read_str(ptr)
                containers.append({"role": lbl, "logical_path": p_str})
                
    # Lighting table at 0x80174D20
    light_data = struct.unpack(">9f", dol.read(0x80174D20 + i * 36, 36))
    ambient = list(light_data[0:3])
    directional = list(light_data[3:6])
    direction = list(light_data[6:9])
    
    # Find matching disc files
    folder = ""
    if containers:
        folder = containers[0]["logical_path"].split("\\")[1] if "\\" in containers[0]["logical_path"] else ""
    folder_files = [f.strip() for f in all_disc_files if f"/{folder}/" in f.upper()]
    
    inventory.append({
        "arena_id": i,
        "code": code,
        "english_card_title": ENGLISH_TITLES.get(code, code),
        "localized_name_id": name_id,
        "localized_name": loc_name,
        "environment_record": f"0x{env_ptr:08x}",
        "folder": folder,
        "tec_path": tec_path,
        "containers": containers,
        "disc_files": folder_files,
        "lighting": {
            "ambient_rgb": ambient,
            "directional_rgb": directional,
            "direction": direction
        }
    })

print(json.dumps(inventory, indent=2))
(ROOT / "build/research/arena-inventory.json").write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
print(f"\nInventory recovered for {len(inventory)} arenas.")
