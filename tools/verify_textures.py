"""Check native GMF2 metadata against the original loader and every pixel against Dolphin."""
import argparse
import binascii
import hashlib
import json
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path

from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from texture_oracle import build_oracle
from trace_gmf import trace_reader


def read_png(path):
    data = Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Incorrect PNG signature")
    pos, compressed, dimensions = 8, bytearray(), None
    while pos < len(data):
        if len(data) - pos < 12:
            raise ValueError("Truncated PNG chunk")
        size = struct.unpack_from(">I", data, pos)[0]
        tag = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + size]
        if pos + size + 12 > len(data) or struct.unpack_from(">I", data, pos + size + 8)[0] != binascii.crc32(tag + payload):
            raise ValueError("PNG chunk length/CRC mismatch")
        if tag == b"IHDR":
            width, height, bits, color, compression, filtering, interlace = struct.unpack(">2I5B", payload)
            if (bits, color, compression, filtering, interlace) != (8, 6, 0, 0, 0):
                raise ValueError("Unexpected PNG layout")
            dimensions = width, height
        elif tag == b"IDAT":
            compressed.extend(payload)
        pos += size + 12
        if tag == b"IEND":
            if pos != len(data):
                raise ValueError("Trailing bytes after PNG")
            break
    if dimensions is None or not compressed:
        raise ValueError("PNG has no image")
    width, height = dimensions
    raw = zlib.decompress(compressed)
    stride = width * 4 + 1
    if len(raw) != stride * height or any(raw[y * stride] for y in range(height)):
        raise ValueError("Incorrect PNG row framing")
    return width, height, b"".join(raw[y * stride + 1:(y + 1) * stride] for y in range(height))


def run(executable, *args, expected_code=0):
    # Exercise the same hidden-console startup used by run_pc_preview.ps1.
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = subprocess.SW_HIDE
    result = subprocess.run([str(executable), *map(str, args)], capture_output=True, text=True,
                            startupinfo=startup)
    if result.returncode != expected_code:
        raise AssertionError(f"Native command {args!r}: code {result.returncode}, expected {expected_code}: {result.stderr}")
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zig", type=Path, required=True)
    parser.add_argument("--native-exe", type=Path, required=True)
    args = parser.parse_args()
    output = ROOT / "build/pc/texture-verification.json"
    begin_report(output)
    native, _, native_sha256 = validate_native_build(args.native_exe)
    reference, reference_info = build_oracle(args.zig)
    oracle = subprocess.Popen([str(reference)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    asset_root = ROOT / "game/assets/files"
    files = sorted((asset_root / "GFX/FE").glob("*.gmf")) + [asset_root / "GFX/SFX/FONT.gmf"]
    dol = Dol(ROOT / "baserom.dol")
    verified, unsupported, pixels, formats, malformed = [], [], 0, set(), []
    try:
        with tempfile.TemporaryDirectory(prefix="wotw-texture-check-") as temporary:
            temp = Path(temporary)

            def check_file(path, root, logical):
                nonlocal pixels
                trace = trace_reader(path, dol)
                actual = json.loads(run(native, "--texture-info", root, logical))
                if len(actual) != len(trace["textures"]):
                    raise AssertionError(f"{path.name}: native texture count differs from original")
                data = path.read_bytes()
                checked = []
                for index, (texture, expected) in enumerate(zip(actual, trace["textures"])):
                    metadata = {key: value for key, value in texture.items() if key != "index"}
                    if texture["index"] != index or metadata != expected:
                        raise AssertionError(f"{path.name} texture {index}: native metadata differs from actual original reader")
                    width, height, fmt = texture["width"], texture["height"], texture["format"]
                    size = width * height // 2 if fmt == 14 else width * height * (4 if fmt == 6 else 1)
                    raw = data[texture["data_offset"]:texture["data_offset"] + size]
                    palette = data[texture["palette_offset"]:texture["palette_offset"] + texture["palette_entries"] * 2] if fmt == 9 else b""
                    oracle.stdin.write(struct.pack("<5I", width, height, fmt, len(raw), len(palette)) + raw + palette)
                    oracle.stdin.flush()
                    reference_pixels = oracle.stdout.read(width * height * 4)
                    if len(reference_pixels) != width * height * 4:
                        raise RuntimeError("Independent texture oracle returned a short image")
                    png = temp / "texture.png"
                    run(native, "--export-texture", root, logical, index, png)
                    w, h, rgba = read_png(png)
                    if (w, h) != (width, height) or rgba != reference_pixels:
                        raise AssertionError(f"{path.name} texture {index}: decoded native pixels differ from Dolphin reference")
                    pixels += width * height
                    formats.add(fmt)
                    checked.append({**texture, "rgba_sha256": hashlib.sha256(rgba).hexdigest()})
                return {"path": path.relative_to(asset_root).as_posix() if path.is_relative_to(asset_root) else path.name,
                        "sha256": hashlib.sha256(data).hexdigest(), "textures": checked}

            for path in files:
                logical = str(path.relative_to(asset_root).with_suffix(".PS2"))
                if struct.unpack_from(">I", path.read_bytes(), 16)[0]:
                    run(native, "--texture-info", asset_root, logical, expected_code=24)
                    unsupported.append(path.relative_to(asset_root).as_posix())
                    continue
                verified.append(check_file(path, asset_root, logical))

            asset_pixels = pixels
            # Mipmap payload fixture: preserve the real background base level,
            # add complete synthetic lower levels and trace the original reader.
            bg = bytearray((asset_root / "GFX/FE/BG1.gmf").read_bytes())
            bg[0xe0] = 1
            extra = sum((((512 >> level) + 7) & ~7) ** 2 // 2 for level in range(1, 10))
            bg.extend(bytes(extra)); struct.pack_into(">I", bg, 12, len(bg))
            fixture = temp / "MIP.GMF"; fixture.write_bytes(bg)
            mipmap = check_file(fixture, temp, "MIP.PS2")

            # Compression endpoints/selectors exercise opaque, transparent and
            # equal-endpoint CMPR modes independently of the shipped artwork.
            cmpr = bytearray((asset_root / "GFX/FE/BG1.gmf").read_bytes())
            cmpr[0x120:0x140] = b"".join(struct.pack(">HH4B", c0, c1, 0x1b, 0xe4, 0xaa, 0xff)
                                             for c0, c1 in [(0xf800, 0x001f), (0x001f, 0xf800),
                                                            (0x07e0, 0x07e0), (0xffff, 0)])
            fixture = temp / "CMPR.GMF"; fixture.write_bytes(cmpr)
            compression_fixture = check_file(fixture, temp, "CMPR.PS2")

            good = (asset_root / "GFX/FE/BG1.gmf").read_bytes()
            mutations = [("truncated_payload", len(good) - 1, 0, True),
                         ("invalid_descriptor", 68, 0xfffffffe, False),
                         ("invalid_name_index", 0x110, 99, False),
                         ("excessive_reference_count", 20, 0x7fffffff, False)]
            fixture = temp / "BAD.GMF"
            for name, offset, value, truncate in mutations:
                bad = bytearray(good[:offset] if truncate else good)
                if truncate:
                    struct.pack_into(">I", bad, 12, len(bad))
                else:
                    struct.pack_into(">I", bad, offset, value)
                fixture.write_bytes(bad)
                run(native, "--texture-info", temp, "BAD.PS2", expected_code=24)
                malformed.append(name)
            font = bytearray((asset_root / "GFX/SFX/FONT.gmf").read_bytes())
            font[1088] = 250 # Real font palette has entries 0..249.
            fixture.write_bytes(font)
            run(native, "--export-texture", temp, "BAD.PS2", 1, temp / "bad.png", expected_code=26)
            malformed.append("out_of_range_palette_index")
            for name, original, offset, value in [
                ("unsupported_texture_format", good, 0xe1, 5),
                ("unsupported_palette_format", (asset_root / "GFX/SFX/FONT.gmf").read_bytes(), 0x13b, 0),
                ("unsupported_small_dimensions", good, 0xd8, 2),
            ]:
                bad = bytearray(original); bad[offset] = value; fixture.write_bytes(bad)
                run(native, "--texture-info", temp, "BAD.PS2", expected_code=24)
                malformed.append(name)

            preview = ROOT / "build/pc/window-preview.png"
            run(native, "--preview-test", asset_root, "GFX\\FE\\BG1.PS2", 1, preview)
            w, h, rendered = read_png(preview)
            if (w, h) != (760, 620) or len(set(rendered[0::4])) < 16:
                raise AssertionError("Native window capture is empty or has incorrect dimensions")
            # Center pixel must come from the decoded image, not just the footer.
            run(native, "--export-texture", asset_root, "GFX\\FE\\BG1.PS2", 1, ROOT / "build/pc/BG1.png")
            _, _, decoded = read_png(ROOT / "build/pc/BG1.png")
            center = rendered[(288 * w + 380) * 4:(288 * w + 380) * 4 + 4]
            if center != decoded[(256 * 512 + 256) * 4:(256 * 512 + 256) * 4 + 4]:
                raise AssertionError("Native GDI window did not paint the decoded background at its center")
            run(native, "--export-texture", asset_root, "GFX\\SFX\\FONT.PS2", 1, ROOT / "build/pc/FONT.png")
            run(native, "--preview-test", asset_root, "GFX\\FE\\FE.PS2", 3, ROOT / "build/pc/character-preview.png")
    finally:
        oracle.stdin.close()
        try:
            oracle.wait(timeout=5)
        except subprocess.TimeoutExpired:
            oracle.kill(); oracle.wait()
        if oracle.returncode:
            raise RuntimeError(f"Texture oracle failed: {oracle.returncode}")
    sources = ["tools/verify_textures.py", "tools/texture_oracle.py", "tools/trace_gmf.py",
               "tools/analyze_startup.py", "tools/ppc_harness.py", "tools/dol.py", "tools/native_pc.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "executable_sha256": native_sha256,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "containers": verified, "container_count": len(verified), "texture_count": sum(len(c["textures"]) for c in verified),
              "pixels_compared": pixels, "asset_pixels_compared": asset_pixels,
              "formats_verified": sorted(formats), "reference": reference_info,
              "mipmap_fixture": mipmap, "compression_fixture": compression_fixture, "malformed_inputs_rejected": malformed,
              "geometry_containers_rejected": unsupported,
              "window_test": {"passed": True, "capture": str(preview), "width": 760, "height": 620,
                              "checks": ["visible GUI with hidden console startup", "real Win32 paint",
                                         "decoded background center pixel", "arrow-key texture navigation"]},
              "scope": "Texture-only GMF2 path, CMPR/RGBA8/C8 RGB5A3 base levels; original GX rendering and game frame rendering unverified"}
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("status", "container_count", "texture_count", "pixels_compared", "formats_verified")}, indent=2))
    print(output)


if __name__ == "__main__":
    main()
