"""Audit default Tom/Jerry scale through original facing, skin and render code."""
import argparse
import hashlib
import json
import math
import struct
import tempfile
from pathlib import Path

from capstone import Cs, CS_ARCH_PPC, CS_MODE_32, CS_MODE_BIG_ENDIAN
from dol import Dol
from export_characters import character_bytes, CHARACTERS
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from trace_character_skin import original_skin
from trace_gmf import OBJECT
from verify_textures import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe", type=Path, required=True)
    args = parser.parse_args()
    report_path = ROOT / "build/pc/character-scale-verification.json"
    begin_report(report_path)
    native, _, native_hash = validate_native_build(args.native_exe)
    dol = Dol(ROOT / "baserom.dol")
    cs = Cs(CS_ARCH_PPC, CS_MODE_32 | CS_MODE_BIG_ENDIAN)
    # The normal player path constructs a facing basis, passes that same
    # matrix to Process, and forwards it to the character renderer.
    ranges = [(0x80041c24, 12), (0x80041e44, 28), (0x80039a6c, 4),
              (0x8003b4bc, 12), (0x800b0c00, 12), (0x800b0c60, 20)]
    chain = [{"address": hex(a), "instructions": [f"{i.mnemonic} {i.op_str}"
              for i in cs.disasm(dol.read(a, n), a)]} for a, n in ranges]
    if chain[0]["instructions"][-1] != "bl 0x80003a0c" or chain[1]["instructions"][-1] != "bl 0x80039848":
        raise AssertionError("Original player matrix call chain changed")
    root = ROOT / "game/assets/files"
    reports, compared, maximum_error = {}, 0, 0.0
    with tempfile.TemporaryDirectory(prefix="wotw-scale-") as folder:
        for character, relative in enumerate(CHARACTERS):
            path = root / "GFX/CAST" / relative
            record = dol.read(0x8017d468 + character * 0xd8, 0xd8)
            expected_path = b"GFX\\CAST\\" + (b"JERRY\\" if character else b"TOM\\")
            if record[0x40:].split(b"\0", 1)[0] != expected_path:
                raise AssertionError("Original character ID/path mapping differs")
            loaded = {}
            model, metadata = character_bytes(path, idle_dump=loaded)
            if model != path.with_suffix(".wcm").read_bytes():
                raise AssertionError("Current native mesh differs from original export")
            snapshot = loaded["snapshot"]
            cpu, machine = snapshot["cpu"], snapshot["machine"]
            machine.functions.update(face=(0x80003a0c, None), render_matrix=(0x800b6aa8, None))
            machine.symbols.update(face=0x80003a0c, render_matrix=0x800b6aa8)
            node = struct.unpack_from(">I", snapshot["object"], 20)[0]
            scale = struct.unpack(">f", cpu.mem_read(node + 0x2c, 4))[0]
            expected_scale = 1 / (2048 if character else 1024)
            if scale != expected_scale:
                raise AssertionError("Original render quantization scale differs")
            world, facing, render = 0x81350000, 0x81350100, 0x81360000
            ground = metadata["bounds"][1]
            translation = (77 if character else 45, -ground, 112 if character else 100)
            basis_cases = []
            for direction in ((0, 0, 1), (1, 0, 0), (1, 0, 1), (-3, 0, 7), (5, 0, -2)):
                cpu.mem_write(world, struct.pack(">16f", 1,0,0,0,0,1,0,0,0,0,1,0,*translation,1))
                cpu.mem_write(facing, struct.pack(">3f", *direction))
                machine.call("face", world, facing)
                matrix = struct.unpack(">16f", cpu.mem_read(world, 64))
                lengths = [math.sqrt(sum(matrix[c*4+k]**2 for k in range(3))) for c in range(3)]
                if any(abs(length - 1) > 2e-7 for length in lengths):
                    raise AssertionError("Original normal facing matrix is not unit scale")
                machine.call("render_matrix", render, world, node)
                result = struct.unpack(">16f", cpu.mem_read(render + 16, 64))
                if any(abs(result[c*4+k] - matrix[c*4+k]*scale) > 1e-10 for c in range(3) for k in range(3)):
                    raise AssertionError("Original render matrix adds an unexpected scale")
                basis_cases.append({"direction": direction, "axis_lengths": lengths})
            cases = []
            motion = path.with_suffix(".wca").read_bytes()
            samples = struct.unpack_from(">I", motion, 36)[0]
            for seconds in (0, .15, (samples-1)/60):
                sample = int(math.floor((seconds*60) % samples))
                cpu.mem_write(0x81205000, struct.pack(">fhhf", sample*.5, -1, 0, 0))
                machine.call("frame", 0x81204000, OBJECT, loaded["animation_index"], 0x81205000)
                machine.call("joints", 0x81208000, OBJECT, 0x81204000, 0, instruction_budget=1000000)
                arrays = {}
                for array, _, _ in loaded["skin_keys"]:
                    if array not in arrays:
                        entries = struct.unpack(">H", cpu.mem_read(array+2, 2))[0]
                        arrays[array] = original_skin(snapshot, array, 3, entries, scale)
                cpu.mem_write(facing, struct.pack(">3f", 1, 0, 1))
                machine.call("face", world, facing)
                machine.call("render_matrix", render, world, node)
                matrix = struct.unpack(">16f", cpu.mem_read(render+16, 64))
                pose = Path(folder) / "pose.bin"
                run(native, "--export-character-pose", root, f"{character},{seconds:.17g}", pose)
                data = pose.read_bytes()
                if data[:4] != b"WCP1" or len(data) != 8+12*len(loaded["vertex_indices"]) or struct.unpack_from("<I", data, 4)[0] != len(loaded["vertex_indices"]):
                    raise AssertionError("Unexpected native pose shape")
                error, native_y, original_y = 0.0, [], []
                for i, vertex in enumerate(loaded["vertex_indices"]):
                    array, index, _ = loaded["skin_keys"][vertex]
                    # original_skin exposes world-sized local coordinates.
                    # Undo that convenience conversion, then apply the real
                    # original render matrix to its raw kernel output.
                    raw = [p/scale for p in arrays[array][index]]
                    expected = [sum(raw[u]*matrix[u*4+k] for u in range(3))+matrix[12+k] for k in range(3)]
                    actual = struct.unpack_from("<3f", data, 8+i*12)
                    error = max(error, max(abs(actual[k]-expected[k]) for k in range(3)))
                    native_y.append(actual[1]); original_y.append(expected[1])
                if error > .00003:
                    raise AssertionError(f"Native size/transform differs from original: {error}")
                compared += len(loaded["skin_sources"])
                maximum_error = max(maximum_error, error)
                cases.append({"seconds": seconds, "sample": sample, "max_position_error": error,
                              "original_height": max(original_y)-min(original_y),
                              "native_height": max(native_y)-min(native_y)})
            reports["Jerry" if character else "Tom"] = {
                "source_sha256": metadata["source_sha256"], "render_quantization_scale": scale,
                "additional_uniform_scale": 1.0, "basis_cases": basis_cases, "poses": cases}
    sources = ["tools/verify_character_scale.py", "tools/export_characters.py", "tools/trace_character_skin.py",
               "tools/trace_gmf.py", "tools/gmf_scene.py", "port/kitchen_map.cpp", "port/kitchen_map.h"]
    assets = ["GFX/CAST/"+str(Path(relative).with_suffix(suffix)).replace("\\", "/")
              for relative in CHARACTERS for suffix in (".GCD", ".wcm", ".wca")]
    report = {"status": "passed", "dol_sha1": dol.sha1, "executable_sha256": native_hash,
              "original_matrix_chain": chain, "characters": reports, "pose_cases": 6,
              "unique_vertices_per_pose_compared": compared, "max_position_error": maximum_error,
              "standing_idle_height_ratio": reports["Tom"]["poses"][0]["original_height"]/reports["Jerry"]["poses"][0]["original_height"],
              "source_sha256": {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
              "assets": {p: hashlib.sha256((root/p).read_bytes()).hexdigest() for p in assets},
              "scope": "Normal default Tom/Jerry standing idle; original facing basis, mesh quantization and render matrix. Port spawn positions/grounding and camera remain approximations; excludes exceptional gameplay states and facial morphs."}
    report_path.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(f"Original character scale passed: ratio {report['standing_idle_height_ratio']:.6f}, {compared:,} vertex/time checks, max error {maximum_error:.8f}")


if __name__ == "__main__":
    main()
