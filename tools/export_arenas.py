"""Export native 3D WKM2 maps for any or all arenas."""
import argparse
import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gmf_scene import recover_scene
from ppc_harness import ROOT

ARENAS = [
    {
        "id": 0, "code": "KT", "folder": "KITCHEN",
        "main": "KITCHEN.gmf", "healthy": "healthy.gmf", "map_bin": "kitchen_map.bin",
        "expected_meshes": 278, "floor_mesh": 236
    },
    {
        "id": 1, "code": "HH", "folder": "HAUNTED",
        "main": "HAUNTED.gmf", "healthy": "healthy.gmf", "map_bin": "haunted_map.bin",
        "expected_meshes": 163, "floor_mesh": 138
    },
    {
        "id": 2, "code": "SC", "folder": "SCRAP",
        "main": "SCRAP.gmf", "healthy": "healthy.gmf", "map_bin": "scrap_map.bin",
        "expected_meshes": 160, "floor_mesh": 122
    },
    {
        "id": 3, "code": "SH", "folder": "SHIP",
        "main": "SHIP.gmf", "healthy": "healthy.gmf", "map_bin": "ship_map.bin",
        "expected_meshes": 389, "floor_mesh": 312
    },
    {
        "id": 4, "code": "CB", "folder": "CABIN",
        "main": "CABIN.gmf", "healthy": "healthy.gmf", "map_bin": "cabin_map.bin",
        "expected_meshes": 371, "floor_mesh": 347
    },
    {
        "id": 5, "code": "BQ", "folder": "BANQUET",
        "main": "BANQUET.gmf", "healthy": "health.gmf", "map_bin": "banquet_map.bin",
        "expected_meshes": 132, "floor_mesh": 5
    },
    {
        "id": 6, "code": "BH", "folder": "ISLAND",
        "main": "BEACH.gmf", "healthy": "healthy.gmf", "map_bin": "beach_map.bin",
        "expected_meshes": 388, "floor_mesh": 374
    },
    {
        "id": 7, "code": "SK", "folder": "BUILDING",
        "main": "SKY.gmf", "healthy": "healthy.gmf", "map_bin": "sky_map.bin",
        "expected_meshes": 232, "floor_mesh": 182
    },
    {
        "id": 8, "code": "LB", "folder": "LAB",
        "main": "LAB.gmf", "healthy": "healthy.gmf", "map_bin": "lab_map.bin",
        "expected_meshes": 155, "floor_mesh": 72
    },
    {
        "id": 9, "code": "WT", "folder": "WILDWEST",
        "main": "WEST.gmf", "healthy": "healthy.gmf", "map_bin": "west_map.bin",
        "expected_meshes": 178, "floor_mesh": 15
    },
    {
        "id": 10, "code": "BX", "folder": "BOXING",
        "main": "BOXING.gmf", "healthy": None, "map_bin": "boxing_map.bin",
        "expected_meshes": 58, "floor_mesh": 20
    },
    {
        "id": 11, "code": "MK", "folder": "MARKET",
        "main": "MARKET.gmf", "healthy": "healthy.gmf", "map_bin": "market_map.bin",
        "expected_meshes": 298, "floor_mesh": 257
    },
    {
        "id": 12, "code": "HL", "folder": "HELL",
        "main": "HELL.gmf", "healthy": None, "map_bin": "hell_map.bin",
        "expected_meshes": 79, "floor_mesh": 17
    },
]

for arena in ARENAS:
    arena['osd']='WILDWEST' if arena['folder']=='WILDWEST' else Path(arena['main']).stem

def arena_bytes(arena_info):
    aid = arena_info["id"]
    code = arena_info["code"]
    folder = arena_info["folder"]
    main_name = arena_info["main"]
    healthy_name = arena_info["healthy"]
    map_bin_name = arena_info["map_bin"]
    expected_m = arena_info["expected_meshes"]

    base = ROOT / "game/assets/files/GFX" / folder
    main_path = base / main_name
    if not main_path.exists():
        raise FileNotFoundError(f"Missing {main_path}")

    main_scene = recover_scene(main_path)
    main_meshes = len(main_scene["meshes"])
    nt = len(main_scene["textures"])

    healthy_scene = None
    healthy_path = None
    secondary_bytes = b""
    healthy_meshes = 0

    if healthy_name:
        healthy_path = base / healthy_name
        if not healthy_path.exists():
            raise FileNotFoundError(f"Missing {healthy_path}")
        healthy_scene = recover_scene(healthy_path)
        healthy_meshes = len(healthy_scene["meshes"])
        secondary_bytes = healthy_path.read_bytes()

    total_meshes = main_meshes + healthy_meshes
    if total_meshes != expected_m:
        raise ValueError(f"Mesh count mismatch for {code}: expected {expected_m}, got {total_meshes}")

    triangles = list(main_scene["triangles"])
    if healthy_scene:
        triangles.extend([
            (mesh + main_meshes, texture + nt if texture != 0xffffffff else texture, flags, vertices)
            for mesh, texture, flags, vertices in healthy_scene["triangles"]
        ])

    body = bytearray()
    # Write texture records
    for source_idx, grp in enumerate((main_scene, healthy_scene) if healthy_scene else (main_scene,)):
        for t in grp["textures"]:
            body.extend(struct.pack(
                ">11I",
                source_idx,
                t["width"],
                t["height"],
                t["format"],
                int(t["mipmaps"]),
                t["data_offset"],
                t.get("palette_offset", 0),
                t.get("palette_entries", 0),
                t.get("palette_format", 0),
                t["wrap_s"],
                t["wrap_t"]
            ))

    # Write triangle records
    for mesh, texture, flags, vertices in triangles:
        body.extend(struct.pack(">3I", mesh, texture, flags))
        for vertex in vertices:
            body.extend(struct.pack(">5f4B", *vertex))

    source_bytes = main_path.read_bytes()
    total_tex = nt + (len(healthy_scene["textures"]) if healthy_scene else 0)

    header = b"WKM2" + struct.pack(
        ">8I",
        36 + len(body),
        len(source_bytes),
        zlib.crc32(source_bytes),
        len(secondary_bytes),
        zlib.crc32(secondary_bytes) if secondary_bytes else 0,
        total_tex,
        total_meshes,
        len(triangles)
    )

    full_data = header + body
    out_file = base / map_bin_name

    report = {
        "arena_id": aid,
        "code": code,
        "folder": folder,
        "map_bin": map_bin_name,
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "source_bytes": len(source_bytes),
        "secondary_bytes": len(secondary_bytes),
        "mesh_count": total_meshes,
        "texture_count": total_tex,
        "triangles": len(triangles),
        "output_bytes": len(full_data),
    }

    return full_data, report

def export_arena(arena_info):
    full_data, report = arena_bytes(arena_info)
    out_file=ROOT/'game/assets/files/GFX'/arena_info['folder']/arena_info['map_bin']
    out_file.write_bytes(full_data)
    report_path=ROOT/'build/research'/f"{arena_info['folder'].lower()}-export.json"
    report_path.write_text(json.dumps(report,indent=2)+'\n')
    print(f"[{arena_info['code']}] Exported {len(full_data)} bytes to {out_file.relative_to(ROOT)}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arena", type=str, default="all", help="Arena code, id, or 'all'")
    args = parser.parse_args()

    to_export = []
    if args.arena == "all":
        to_export = ARENAS
    else:
        for a in ARENAS:
            if str(a["id"]) == args.arena or a["code"].lower() == args.arena.lower() or a["folder"].lower() == args.arena.lower():
                to_export.append(a)
        if not to_export:
            print(f"Unknown arena: {args.arena}")
            sys.exit(1)

    for a in to_export:
        export_arena(a)

if __name__ == "__main__":
    main()
