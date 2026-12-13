"""Differentially verify the SRAM status accessor against the pristine DOL."""
import hashlib
import json

from build_player_verification import build_player_verification
from dol import Dol
from ppc_harness import ROOT
from verify_player import PlayerHarness


TARGET = {"__OSSyncSram": 0x8008CA7C}
SRAM_STATUS = 0x801ED6EC


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    build_player_verification()
    elf = ROOT / "build/research/player_candidates.elf"
    dol_path = ROOT / "baserom.dol"
    harness = PlayerHarness(Dol(dol_path), elf)
    values = (0, 1, 0xFFFFFFFF, 0xA5C35A7E)
    for value in values:
        harness.write_both(SRAM_STATUS, value.to_bytes(4, "big"))
        harness.compare("__OSSyncSram")

    count = harness.compared_calls["__OSSyncSram"]
    if count != len(values):
        raise AssertionError(f"Expected {len(values)} comparisons, got {count}")
    inputs = (
        "research/player_candidates.cpp",
        "tools/verify_sram_status.py",
        "tools/verify_player.py",
        "tools/ppc_harness.py",
        "tools/build_player_verification.py",
        "tools/dol.py",
    )
    report = {
        "status": "passed",
        "suite": "sram_status",
        "per_function": {"__OSSyncSram": count},
        "per_function_addresses": TARGET,
        "cases": list(values),
        "source_sha256": {path: sha256(ROOT / path) for path in inputs},
        "elf_path": "build/research/player_candidates.elf",
        "elf_sha256": sha256(elf),
        "dol_sha1": Dol(dol_path).sha1,
    }
    out = ROOT / "build/research/sram-status-verification.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
