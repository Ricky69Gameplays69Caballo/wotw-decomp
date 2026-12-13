"""Differentially verify the compact audio-handle retain/release helpers."""
import hashlib
import json
from pathlib import Path

from build_player_verification import build_player_verification
from dol import Dol
from ppc_harness import ROOT
from verify_player import FUNCTIONS, PlayerHarness


TARGETS = {
    "func_8007C24C": 0x8007C24C,
    "musunk_FUN_8007c2f0": 0x8007C2F0,
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    build_player_verification()
    elf = ROOT / "build/research/player_candidates.elf"
    dol_path = ROOT / "baserom.dol"
    harness = PlayerHarness(Dol(dol_path), elf)

    # Retain copies both handle words, then increments the target reference
    # count. Cover null and non-null handles, ordinary counts, and u32 wrap.
    retain_cases = [
        (0x815E1000, 0x815E2000, 0, 0x13579BDF, None),
        (0x815E1010, 0x815E2010, 0x815E3000, 0x2468ACE0, 0),
        (0x815E1020, 0x815E2020, 0x815E3100, 0xFFFFFFFF, 9),
        (0x815E1030, 0x815E2030, 0x815E3200, 0xFFFFFFFF, 0xFFFFFFFF),
    ]
    for src, dst, obj, extra, refcount in retain_cases:
        harness.write_both(src, obj.to_bytes(4, "big") + extra.to_bytes(4, "big"))
        ranges = [(src, 8), (dst, 8)]
        if obj:
            harness.write_both(obj + 0x44, int(refcount).to_bytes(4, "big"))
            ranges.append((obj + 0x44, 4))
        harness.compare("func_8007C24C", dst, src, mem_ranges=tuple(ranges))

    # Release clears only non-null handles and decrements their shared count.
    release_cases = [
        (0x815E4000, 0, None),
        (0x815E4010, 0x815E5000, 1),
        (0x815E4020, 0x815E5100, 0xFFFFFFFF),
    ]
    for handle, obj, refcount in release_cases:
        harness.write_both(handle, obj.to_bytes(4, "big"))
        ranges = [(handle, 4)]
        if obj:
            harness.write_both(obj + 0x44, int(refcount).to_bytes(4, "big"))
            ranges.append((obj + 0x44, 4))
        harness.compare("musunk_FUN_8007c2f0", handle, mem_ranges=tuple(ranges))

    counts = {name: harness.compared_calls[name] for name in TARGETS}
    if any(count <= 0 for count in counts.values()):
        raise AssertionError(f"A target was not compared: {counts}")

    inputs = (
        "research/player_candidates.cpp",
        "tools/verify_audio_handle_refcount.py",
        "tools/verify_player.py",
        "tools/ppc_harness.py",
        "tools/build_player_verification.py",
        "tools/dol.py",
    )
    report = {
        "status": "passed",
        "suite": "audio_handle_refcount",
        "per_function": counts,
        "per_function_addresses": TARGETS,
        "cases": {"retain": len(retain_cases), "release": len(release_cases)},
        "source_sha256": {path: sha256(ROOT / path) for path in inputs},
        "elf_path": "build/research/player_candidates.elf",
        "elf_sha256": sha256(elf),
        "dol_sha1": Dol(dol_path).sha1,
    }
    out = ROOT / "build/research/audio-handle-refcount-verification.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
