"""Compare all native Tom/Jerry body clips with original joint and skin code."""
import argparse
import hashlib
import json
import math
import struct
import tempfile
from pathlib import Path
from export_characters import character_bytes, CHARACTERS
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from trace_character_skin import original_skin
from trace_gmf import OBJECT
from verify_textures import run


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--native-exe", type=Path, required=True)
    p.add_argument("--clips", type=int, nargs='+', help="Verify selected clip IDs for both characters; retain the full catalog and browser checks")
    args = p.parse_args()
    if args.clips is not None and (len(set(args.clips))!=len(args.clips) or any(c<0 or c>255 for c in args.clips)):
        p.error('Clip IDs must be unique values from 0 through 255')
    output = ROOT/"build/pc"/("selected-character-animation-verification.json" if args.clips else "character-animation-verification.json")
    begin_report(output)
    native, _, sha = validate_native_build(args.native_exe)
    root = ROOT/"game/assets/files"
    catalog = json.loads(run(native, "--character-animations", root))["characters"]
    reports, assets, pose_cases, comparisons, matrices, max_error = {}, [], 0, 0, 0, 0.0
    with tempfile.TemporaryDirectory(prefix="wotw-clips-") as folder:
        temp = Path(folder)
        for character, relative in enumerate(CHARACTERS):
            path = root/"GFX/CAST"/relative
            loaded = {}
            _, metadata = character_bytes(path, idle_dump=loaded)
            snapshot = loaded["snapshot"]
            cpu, machine = snapshot["cpu"], snapshot["machine"]
            count = struct.unpack_from(">H", snapshot["object"], 50)[0]
            pointer = struct.unpack_from(">I", snapshot["object"], 56)[0]
            expected = []
            for index in range(count):
                animation_id, frames = struct.unpack(">2H", cpu.mem_read(pointer+index*16, 4))
                expected.append({"id": animation_id, "index": index, "source_frames": frames, "samples": frames*2-1})
            expected.sort(key=lambda c: c["id"])
            if catalog[character]["clips"] != expected:
                raise AssertionError("Native clip catalog differs from original animation records")
            bank_indices = {clip['id']:i for i,clip in enumerate(expected)}
            if args.clips is not None:
                if any(c not in bank_indices for c in args.clips):
                    raise AssertionError('Selected clip is absent from an original character catalog')
                expected = [clip for clip in expected if clip['id'] in args.clips]
            bank = path.with_suffix(".wcb").read_bytes()
            ground = metadata["bounds"][1]
            cases, character_error = [], 0.0
            for clip_index, clip in enumerate(expected):
                offset = struct.unpack_from(">I", bank, 40+bank_indices[clip['id']]*20+16)[0]
                selected = {0, (clip["samples"]-1)//2, clip["samples"]-1}
                for sample in range(clip["samples"]):
                    cpu.mem_write(0x81205000, struct.pack(">fhhf", sample*.5, -1, 0, 0))
                    if machine.call("frame", 0x81204000, OBJECT, clip["index"], 0x81205000) != 1:
                        raise AssertionError("Original frame constructor rejected clip")
                    machine.call("joints", 0x81208000, OBJECT, 0x81204000, 0, instruction_budget=1000000)
                    original_matrices = bytes(cpu.mem_read(0x81208000, 44*64))
                    if bank[offset+sample*44*64:offset+(sample+1)*44*64] != original_matrices:
                        raise AssertionError(f"{relative} clip {clip['id']} sample {sample}: joint matrices differ")
                    matrices += 44
                    if sample not in selected:
                        continue
                    arrays = {}
                    for array, _, _ in loaded["skin_keys"]:
                        if array not in arrays:
                            entries = struct.unpack(">H", cpu.mem_read(array+2, 2))[0]
                            arrays[array] = original_skin(snapshot, array, 3, entries, 1/(2048 if character else 1024))
                    pose = temp/"pose.bin"
                    # Stay inside this tick to avoid decimal conversion landing
                    # infinitesimally below a tick boundary in either runtime.
                    seconds = sample/60+1e-8
                    run(native, "--export-character-pose", root, f"{character},{seconds:.17g},{clip['id']}", pose)
                    data = pose.read_bytes()
                    if data[:4] != b"WCP1" or struct.unpack_from("<I", data, 4)[0] != len(loaded["vertex_indices"]) or len(data) != 8+len(loaded["vertex_indices"])*12:
                        raise AssertionError("Native clip pose shape differs")
                    error = 0.0
                    for i, vertex in enumerate(loaded["vertex_indices"]):
                        array, index, _ = loaded["skin_keys"][vertex]
                        x, y, z = arrays[array][index]
                        original = ((77 if character else 45)+(x+z)*math.sqrt(.5), y-ground,
                                    (112 if character else 100)+(z-x)*math.sqrt(.5))
                        actual = struct.unpack_from("<3f", data, 8+i*12)
                        error = max(error, max(abs(actual[k]-original[k]) for k in range(3)))
                    if error > .0001:
                        raise AssertionError(f"{relative} clip {clip['id']} sample {sample}: native skin error {error}")
                    max_error = max(max_error, error); character_error = max(character_error, error)
                    pose_cases += 1; comparisons += len(loaded["skin_sources"])
                    cases.append({"id": clip["id"], "sample": sample, "max_position_error": error})
                if (clip_index+1) % 10 == 0 or clip_index+1==len(expected):
                    print(f"{path.stem}: verified {clip_index+1}/{len(expected)} original clips", flush=True)
            reports["Jerry" if character else "Tom"] = {"clips": len(expected), "original_catalog_count":count, "samples": sum(c["samples"] for c in expected),
                "catalog": expected, "poses": cases, "max_position_error": character_error}
            assets.extend("GFX/CAST/"+str(Path(relative).with_suffix(s)).replace("\\", "/") for s in (".GCD", ".wcm", ".wca", ".wcb"))
        controls = run(native, "--character-animation-test", root).strip()
        if "All 180 clips" not in controls:
            raise AssertionError("Native animation controls verification incomplete")
        for argument in ("0,0,255", "1,0,999", "2,0,12", "0,nan,3", "0,-1,3", "0,0,3junk", "0,0,", "0,0,-1"):
            run(native, "--export-character-pose", root, argument, temp/"bad.bin", expected_code=25)
        # Validate the fixture before rejection cases so a missing dependency
        # cannot make every malformed bank appear to be correctly rejected.
        for relative in assets+["GFX/KITCHEN/KITCHEN.gmf", "GFX/KITCHEN/healthy.gmf", "GFX/KITCHEN/kitchen_map.bin"]:
            destination = temp/relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes((root/relative).read_bytes())
        run(native, "--character-animations", temp)
        malformed = []
        for relative in CHARACTERS:
            path = (temp/"GFX/CAST"/relative).with_suffix(".wcb")
            bank = path.read_bytes(); first_pose = struct.unpack_from(">I", bank, 56)[0]
            cases = [("truncated_header", bank[:20]), ("truncated_pose", bank[:-1])]
            def change(name, offset, data):
                b = bytearray(bank); b[offset:offset+len(data)] = data; cases.append((name, b))
            for name, offset, value in (("source_crc", 12, 0), ("idle_crc", 20, 0), ("bones", 24, 45),
                    ("count", 28, 0xffffffff), ("rate", 32, 30), ("total", 36, 0), ("id", 40, 256),
                    ("index", 44, 999), ("frames", 48, 0), ("samples", 52, 999), ("offset", 56, 0),
                    ("duplicate_id", 60, struct.unpack_from(">I", bank, 40)[0]),
                    ("duplicate_index", 64, struct.unpack_from(">I", bank, 44)[0])):
                change(name, offset, struct.pack(">I", value))
            change("magic", 0, b"BAD!")
            change("matrix_nan", first_pose, bytes.fromhex("7fc00000"))
            change("matrix_range", first_pose, struct.pack(">f", 1001))
            change("matrix_affine", first_pose+60, struct.pack(">f", 0))
            for name, data in cases:
                path.write_bytes(data)
                run(native, "--character-animations", temp, expected_code=57)
                malformed.append(relative+":"+name)
            path.unlink()
            run(native, "--character-animations", temp, expected_code=57)
            malformed.append(relative+":missing_bank"); path.write_bytes(bank)
        for character in range(2):
            run(native, "--export-character-model", root, f"{character},0.15,3",
                ROOT/"build/research"/("jerry-kick-preview.png" if character else "tom-kick-preview.png"))
    sources = ["tools/verify_character_animations.py", "tools/export_character_animations.py", "tools/export_characters.py",
               "tools/trace_character_skin.py", "tools/trace_gmf.py", "tools/gmf_scene.py", "tools/ppc_harness.py",
               "port/kitchen_map.cpp", "port/kitchen_map.h", "port/texture_window.cpp", "port/gmf_textures.h", "port/core_host.cpp", "port/frontend.cpp"]
    clip_count = sum(c['clips'] for c in reports.values())
    report = {"status": "passed", "dol_sha1": metadata["dol_sha1"], "executable_sha256": sha,
        "characters": reports, "clips": clip_count, "selected_clip_ids":args.clips, "pose_cases": pose_cases, "joint_matrices_compared": matrices,
        "skin_vertices_compared": comparisons, "max_position_error": max_error, "controls": controls,
        "malformed_assets_rejected": malformed, "invalid_arguments_rejected": 8,
        "source_sha256": {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
        "assets": {p: hashlib.sha256((root/p).read_bytes()).hexdigest() for p in assets},
        "scope": ("Selected original Tom/Jerry skeletal clips" if args.clips else "Every original Tom/Jerry skeletal clip")+" and sampled joint matrices; full catalog, native start/middle/end skin poses, malformed-bank rejection and preview browser controls. This suite does not verify player locomotion, facial morphs, held props, combat or collision; locomotion has a separate report."}
    output.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(f"{'Selected' if args.clips else 'All'} animations passed: {clip_count} clips, {matrices:,} original matrices, {comparisons:,} vertex/time checks, max error {max_error:.8f}", flush=True)


if __name__ == "__main__":
    main()
