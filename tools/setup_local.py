"""Extract the matching executable from a local ISO/RVZ using DolphinTool."""
import argparse
import hashlib
import json
import struct
import subprocess
import tempfile
from pathlib import Path
from dol import Dol, EXPECTED_SHA1

ROOT = Path(__file__).resolve().parents[1]


def extract_iso(path):
    with path.open("rb") as image:
        header = image.read(0x440)
        if len(header) != 0x440 or header[0x1c:0x20] != bytes.fromhex("c2339f3d"):
            raise ValueError("Input is not a GameCube ISO")
        game_id = header[:6].decode("ascii")
        if game_id != "GTJE5L" or header[7] != 0:
            raise ValueError(f"Expected GTJE5L revision 0; found {game_id} rev {header[7]}")
        offset = struct.unpack_from(">I", header, 0x420)[0]
        image.seek(offset)
        dol_header = image.read(256)
        if len(dol_header) != 256:
            raise ValueError("Missing DOL header")
        words = struct.unpack(">64I", dol_header)
        length = max(words[i] + words[36 + i] for i in range(18) if words[36 + i])
        if length > 32 * 1024 * 1024 or offset + length > path.stat().st_size:
            raise ValueError("DOL extends beyond image or exceeds reasonable size")
        image.seek(offset)
        data = image.read(length)
        digest = hashlib.sha1(data).hexdigest()
        if digest != EXPECTED_SHA1:
            raise ValueError(f"Executable mismatch: {digest}; expected {EXPECTED_SHA1}")
        return data, {"game_id": game_id, "revision": header[7], "dol_disc_offset": offset}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--dolphin-tool", type=Path)
    args = parser.parse_args()
    image = args.image.resolve(strict=True)
    if image.suffix.lower() in (".iso", ".gcm"):
        data, manifest = extract_iso(image)
    else:
        if not args.dolphin_tool:
            parser.error("Compressed images require --dolphin-tool")
        tool = args.dolphin_tool.resolve(strict=True)
        with tempfile.TemporaryDirectory(prefix="wotw-") as folder:
            converted = Path(folder) / "source.iso"
            subprocess.run([str(tool), "convert", "-i", str(image), "-o", str(converted),
                            "-f", "iso"], check=True)
            data, manifest = extract_iso(converted)
    target = ROOT / "baserom.dol"
    if target.exists() and target.read_bytes() != data:
        raise ValueError(f"Refusing to replace a different executable: {target}")
    target.write_bytes(data)
    manifest.update(Dol(target).manifest())
    manifest["source_image"] = str(image)
    report = ROOT / "game" / "manifest.json"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {manifest['game_id']} rev 0: {manifest['sha1']}")
    print(f"Executable: {target}")
    print(f"Manifest: {report}")


if __name__ == "__main__":
    main()
