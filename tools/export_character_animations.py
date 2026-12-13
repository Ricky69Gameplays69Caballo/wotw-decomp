"""Export every original Tom/Jerry skeletal clip as a native preview bank."""
import hashlib
import json
import struct
import zlib
from pathlib import Path
from export_characters import character_bytes, idle_bytes, CHARACTERS
from ppc_harness import ROOT
from trace_gmf import OBJECT
from dol import EXPECTED_SHA1


def animation_bank(path, motion, loaded):
    snapshot = loaded["snapshot"]
    cpu, machine = snapshot["cpu"], snapshot["machine"]
    count = struct.unpack_from(">H", snapshot["object"], 50)[0]
    pointer = struct.unpack_from(">I", snapshot["object"], 56)[0]
    records = []
    for index in range(count):
        animation_id, frames = struct.unpack(">2H", cpu.mem_read(pointer+index*16, 4))
        if not 0 < frames <= 512 or animation_id > 255:
            raise ValueError("Unexpected original animation record")
        if machine.call("animation", OBJECT, animation_id) != index:
            raise AssertionError("Original animation ID lookup differs from record order")
        records.append((animation_id, index, frames))
    records.sort()
    if len({r[0] for r in records}) != count:
        raise ValueError("Duplicate original animation ID")
    offset = 40+count*20
    directory, poses, clips = bytearray(), bytearray(), []
    for animation_id, index, frames in records:
        samples = frames*2-1
        directory.extend(struct.pack(">5I", animation_id, index, frames, samples, offset))
        for sample in range(samples):
            cpu.mem_write(0x81205000, struct.pack(">fhhf", sample*.5, -1, 0, 0))
            if machine.call("frame", 0x81204000, OBJECT, index, 0x81205000) != 1:
                raise ValueError("Original clip frame construction failed")
            machine.call("joints", 0x81208000, OBJECT, 0x81204000, 0, instruction_budget=1000000)
            poses.extend(cpu.mem_read(0x81208000, 44*64))
        clips.append({"id": animation_id, "index": index, "source_frames": frames,
                      "samples": samples, "offset": offset, "preview_period": samples/60})
        offset += samples*44*64
        if len(clips) % 10 == 0:
            print(f"{path.stem}: exported {len(clips)}/{count} original body clips", flush=True)
    source = path.read_bytes()
    header = b"WCB1"+struct.pack(">9I", offset, len(source), zlib.crc32(source), len(motion),
                                zlib.crc32(motion), 44, count, 60, sum(c["samples"] for c in clips))
    return header+directory+poses, {"clips": clips, "samples": sum(c["samples"] for c in clips),
        "source_sha256": hashlib.sha256(source).hexdigest(), "dol_sha1": EXPECTED_SHA1,
        "scope": "All original skeletal clips sampled with original interpolation/hierarchy at half-source frames. Preview repeats at 30 source frames/s; gameplay state speeds/transitions, facial morphs and root movement are separate."}


def write_bank(path, model, motion, loaded, reuse=True):
    bank_path = path.with_suffix(".wcb")
    report_path = ROOT/"build/research"/(path.stem.lower()+"-animation-export.json")
    dependencies = ("tools/export_character_animations.py", "tools/export_characters.py", "tools/trace_gmf.py",
                    "tools/gmf_scene.py", "tools/ppc_harness.py", "tools/dol.py")
    binding = {"sources": {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in dependencies},
               "gcd": hashlib.sha256(path.read_bytes()).hexdigest(),
               "model": hashlib.sha256(model).hexdigest(), "idle": hashlib.sha256(motion).hexdigest(),
               "dol": hashlib.sha256((ROOT/"baserom.dol").read_bytes()).hexdigest()}
    if reuse and bank_path.is_file() and report_path.is_file():
        report = json.loads(report_path.read_text(encoding="utf-8"))
        if report.get("binding") == binding and report.get("bank_sha256") == hashlib.sha256(bank_path.read_bytes()).hexdigest():
            return report
    bank, report = animation_bank(path, motion, loaded)
    temporary = bank_path.with_suffix(".wcb.tmp")
    temporary.write_bytes(bank)
    temporary.replace(bank_path)
    report.update(binding=binding, bank_sha256=hashlib.sha256(bank).hexdigest(), bytes=len(bank))
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    for relative in CHARACTERS:
        path = ROOT/"game/assets/files/GFX/CAST"/relative
        loaded = {}
        model, _ = character_bytes(path, idle_dump=loaded)
        motion, _ = idle_bytes(path, model, loaded)
        report = write_bank(path, model, motion, loaded)
        print(f"{path.stem}: {len(report['clips'])} clips, {report['samples']} poses, {report['bytes']:,} bytes", flush=True)
