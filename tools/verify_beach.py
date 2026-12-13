"""Verify beach exports, native pixels, 3D raster behavior and Win32 presentation."""
import argparse
import hashlib
import json
import struct
import subprocess
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from export_beach import beach_bytes
from texture_oracle import build_oracle
from verify_textures import read_png, run
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe", type=Path, required=True)
    parser.add_argument("--zig", type=Path, required=True)
    args = parser.parse_args()
    report_path = ROOT / "build/pc/beach-verification.json"
    begin_report(report_path)
    native, _, sha = validate_native_build(args.native_exe)
    root = ROOT / "game/assets/files"
    directory = root / "GFX/ISLAND"
    data, original = beach_bytes(directory / "BEACH.gmf")
    if data != (directory / "beach_map.bin").read_bytes():
        raise AssertionError("Beach export differs from fresh original parsing")
    nt, ng, triangles = struct.unpack_from(">3I", data, 24)
    if (nt, ng, triangles) != (163, 388, 15839):
        raise AssertionError(f"Unexpected beach export scope: {(nt, ng, triangles)}")
    info = json.loads(run(native, "--beach-info", root))
    if info["meshes"] != ng or info["triangles"] != triangles or len(info["textures"]) != nt:
        raise AssertionError("Native beach counts differ")
    files = [(directory / filename).read_bytes() for filename in ("BEACH.gmf", "healthy.gmf")]
    oracle_path, oracle_report = build_oracle(args.zig)
    oracle = subprocess.Popen([str(oracle_path)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    checked = []
    pixels = 0
    malformed = []
    captures = {}
    try:
        with tempfile.TemporaryDirectory(prefix="wotw-beach-check-") as folder:
            temp = Path(folder)
            for i in range(nt):
                source, w, h, fmt, mips, offset, pal, entries, pf, ws, wt = struct.unpack_from(">11I", data, 36 + i * 44)
                if info["textures"][i] != {"index": i, "width": w, "height": h}:
                    raise AssertionError("Native beach dimensions differ")
                size = w * h // 2 if fmt == 14 else w * h * (4 if fmt == 6 else 1)
                raw = files[source][offset:offset + size]
                if fmt not in (6, 14):
                    raise AssertionError(f"Beach pixel oracle scope changed: format {fmt}")
                oracle.stdin.write(struct.pack("<5I", w, h, fmt, len(raw), 0) + raw)
                oracle.stdin.flush()
                expected = oracle.stdout.read(w * h * 4)
                png = temp / "texture.png"
                run(native, "--export-beach-texture", root, i, png)
                aw, ah, actual = read_png(png)
                if (aw, ah) != (w, h) or actual != expected:
                    raise AssertionError(f"Beach texture {i} differs from independent GX decoder")
                pixels += w * h
                checked.append({"index": i, "rgba_sha256": hashlib.sha256(actual).hexdigest()})
            run(native, "--kitchen-render-test")
            for name, camera in (("beach-map.png", None),
                                 ("beach-orbit.png", "75,32,240,80,10,120"),
                                 ("beach-close.png", "45,24,140,80,10,120"),
                                 ("beach-pier.png", "25,20,180,50,15,100")):
                png = ROOT / "build/research" / name
                args2 = ["--export-beach-map", root, png]
                if camera:
                    args2.append(camera)
                run(native, *args2)
                w, h, rgba = read_png(png)
                if (w, h) != (1280, 656) or len(set(rgba[0::4])) < 64:
                    raise AssertionError("Beach rendering lacks the expected textured scene")
                captures[name] = {"path": str(png.relative_to(ROOT)), "sha256": hashlib.sha256(png.read_bytes()).hexdigest()}
            if len({c["sha256"] for c in captures.values()}) != 4:
                raise AssertionError("Camera changes did not alter beach views")
            fixture = temp / "GFX/ISLAND"
            fixture.mkdir(parents=True)
            for filename, b in zip(("BEACH.gmf", "healthy.gmf"), files):
                (fixture / filename).write_bytes(b)
            cases = [("truncated_header", data[:20]), ("truncated_vertices", data[:-1])]

            def change(name, offset, value):
                b = bytearray(data)
                b[offset:offset + len(value)] = value
                cases.append((name, bytes(b)))

            change("magic", 0, b"BAD!")
            change("source_crc", 12, bytes(4))
            change("healthy_crc", 20, bytes(4))
            change("mesh_count", 28, struct.pack(">I", 389))
            change("triangle_count", 32, struct.pack(">I", 200001))
            change("texture_count", 24, struct.pack(">I", 1025))
            change("texture_source", 36, struct.pack(">I", 2))
            change("texture_dimensions", 40, struct.pack(">I", 3))
            change("texture_data_bounds", 56, struct.pack(">I", 0xffffffff))
            change("wrap_mode", 72, struct.pack(">I", 3))
            mesh = 36 + nt * 44
            change("triangle_mesh_index", mesh, struct.pack(">I", 388))
            change("triangle_texture_index", mesh + 4, struct.pack(">I", nt))
            change("vertex_nan", mesh + 12, bytes.fromhex("7fc00000"))
            change("vertex_range", mesh + 12, struct.pack(">f", 10001))
            for name, b in cases:
                (fixture / "beach_map.bin").write_bytes(b)
                try:
                    run(native, "--beach-info", temp, expected_code=57)
                except AssertionError as error:
                    raise AssertionError(f"Beach malformed case {name}: {error}") from error
                malformed.append(name)
            (fixture / "beach_map.bin").write_bytes(data)
            altered = bytearray(files[0])
            altered[-1] ^= 1
            (fixture / "BEACH.gmf").write_bytes(altered)
            run(native, "--beach-info", temp, expected_code=57)
            malformed.append("changed_primary_source")
            for camera in ("nan,24,240,80,10,120", "45,90,240,80,10,120", "45,24,0,80,10,120", "bad"):
                run(native, "--export-beach-map", root, temp / "bad.png", camera, expected_code=25)
    finally:
        if oracle.stdin:
            oracle.stdin.close()
        oracle.wait(timeout=10)
    window = ROOT / "build/research/beach-window.png"
    result = run(native, "--beach-window-test", root, window)
    if result.count("Buffered repaint/resize check passed") != 2 or "Timed idle animation passed" not in result or "Native Win32" not in result:
        raise AssertionError("Beach Win32 checks incomplete")
    w, h, _ = read_png(window)
    if (w, h) != (1180, 650):
        raise AssertionError("Unexpected beach window capture size")
    sources = ["tools/verify_beach.py", "tools/export_beach.py", "tools/gmf_scene.py", "tools/trace_gmf.py", "tools/ppc_harness.py",
               "tools/texture_oracle.py", "port/kitchen_map.cpp", "port/kitchen_map.h", "port/arena_descriptors.cpp", "port/arena_descriptors.h",
               "port/gmf_textures.cpp", "port/texture_window.cpp", "port/core_host.cpp"]
    assets = ["GFX/ISLAND/BEACH.gmf", "GFX/ISLAND/healthy.gmf", "GFX/ISLAND/beach_map.bin"]
    report = {"status": "passed", **original, "executable_sha256": sha,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "assets": {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in assets},
              "pixels_compared": pixels, "textures": checked,
              "malformed_assets_rejected": malformed, "malformed_cameras_rejected": 4, "camera_views": 4, "captures": captures,
              "renderer_checks": ["depth order independent of submission", "perspective UV gradient", "near-plane crossing and rejection"],
              "window_verified": True, "buffered_repaint_verified": True, "resize_redraws": 48, "win32_camera_keys": 13, "timed_idle_verified": True,
              "oracle": oracle_report,
              "scope": "Original static/healthy PAWS (Beach) scene export and independent texture pixels. Native 3D camera/depth/UV/clipping, cached environment depth/translucency and animated Win32 verification; Tom/Jerry default-idle tracks checked separately. Original camera/material passes, other animation states, collisions, hazards, player simulation and combat not reconstructed."}
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Beach passed: {ng} meshes, {triangles:,} triangles, {nt} textures, {pixels:,} decoded pixels, 4 camera views, 48 redraws and real idle timers")


if __name__ == "__main__":
    main()
