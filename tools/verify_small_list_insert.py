"""Differentially verify the compact environment list-insertion helper."""
import hashlib
import json

from build_player_verification import build_player_verification
from dol import Dol
from ppc_harness import ROOT
from verify_player import PlayerHarness


TARGET = {"func_800D04EC": 0x800D04EC}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    build_player_verification()
    elf = ROOT / "build/research/player_candidates.elf"
    dol_path = ROOT / "baserom.dol"
    harness = PlayerHarness(Dol(dol_path), elf)

    # Push nodes onto empty, populated, self-referencing and overlapping test
    # heads. The operation must preserve the previous head as node->next and
    # replace list->head with the new node.
    cases = [
        (0x815E1000, 0x815E2000, 0),
        (0x815E1100, 0x815E2100, 0x815E3100),
        (0x815E1200, 0x815E2200, 0x815E2200),
        (0x815E1300, 0x815E1310, 0xA5A5A5A5),
    ]
    for list_ptr, node, old_head in cases:
        harness.write_both(list_ptr + 0x10, old_head.to_bytes(4, "big"))
        harness.write_both(node, (0xDEADBEEF).to_bytes(4, "big"))
        harness.compare("func_800D04EC", list_ptr, node,
                        mem_ranges=((list_ptr + 0x10, 4), (node, 4)))

    count = harness.compared_calls["func_800D04EC"]
    if count != len(cases):
        raise AssertionError(f"Expected {len(cases)} comparisons, got {count}")
    inputs = (
        "research/player_candidates.cpp",
        "tools/verify_small_list_insert.py",
        "tools/verify_player.py",
        "tools/ppc_harness.py",
        "tools/build_player_verification.py",
        "tools/dol.py",
    )
    report = {
        "status": "passed",
        "suite": "small_list_insert",
        "per_function": {"func_800D04EC": count},
        "per_function_addresses": TARGET,
        "cases": len(cases),
        "source_sha256": {path: sha256(ROOT / path) for path in inputs},
        "elf_path": "build/research/player_candidates.elf",
        "elf_sha256": sha256(elf),
        "dol_sha1": Dol(dol_path).sha1,
    }
    out = ROOT / "build/research/small-list-insert-verification.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
