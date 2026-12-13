"""Record incomplete legacy gameplay tests without granting completion credit.

This deliberately does not emit player-verification.json or feed the verified
inventory. Legacy tests use service doubles and sometimes patch tested entries;
a passing comparison alone is insufficient evidence for a completed routine.
"""
import ast
import hashlib
import inspect
import json
from pathlib import Path

from build_full_game_inventory import build_inventory
from build_player_verification import build_player_verification
from dol import Dol
import verify_player as gameplay

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "build/research/merged-gameplay-audit.json"


def main():
    inputs = ["baserom.dol", "include/types.h", "research/player.ld",
              "research/player_candidates.cpp", "research/environment_candidates.cpp",
              "research/environment_batch08_candidates.cpp", "tools/verify_player.py",
              "tools/build_player_verification.py", "tools/audit_merged_gameplay.py",
              "tools/build_full_game_inventory.py", "tools/dol.py"]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in inputs}
    REPORT.write_text('{"status": "in_progress"}\n', encoding="utf-8")
    build_player_verification()
    dol = Dol(ROOT / "baserom.dol")
    harness = gameplay.PlayerHarness(dol, ROOT / "build/research/player_candidates.elf")
    gameplay.setup_fixtures(harness)
    sizes = {f["address"]: f["size"] for f in build_inventory()["functions"]}
    compared = harness.compare
    attempted = []
    patched_entries = set()

    def observe(name, *args, **kwargs):
        attempted.append(name)
        address = gameplay.FUNCTIONS[name][0]
        size = sizes.get(address, 4)
        if bytes(harness.original.cpu.mem_read(address, size)) != dol.read(address, size):
            patched_entries.add(name)
        return compared(name, *args, **kwargs)

    harness.compare = observe
    tree = ast.parse(inspect.getsource(gameplay.main))
    tests = [n.value.func.id for n in tree.body[0].body
             if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
             and isinstance(n.value.func, ast.Name) and n.value.func.id.startswith("test_")]
    completed = []
    failure = None
    for name in tests:
        try:
            getattr(gameplay, name)(harness)
            completed.append(name)
        except Exception as error:
            failure = {"batch": name, "function": attempted[-1] if attempted else None,
                       "exception": type(error).__name__, "message": str(error)}
            break
    changed = [p for p, h in hashes.items() if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h]
    counts = {name: count for name, count in harness.compared_calls.items() if count}
    data = {
        "status": "partial" if failure else "legacy_suite_completed",
        "completion_credit": False,
        "limitation": "Diagnostic comparisons only. Service doubles, limited paths/output ranges, and patched original bodies require a stronger per-function audit before completion credit.",
        "source_sha256": hashes, "inputs_changed_during_run": changed,
        "elf_sha256": hashlib.sha256((ROOT / "build/research/player_candidates.elf").read_bytes()).hexdigest(),
        "completed_batches": completed, "scheduled_batch_count": len(tests),
        "comparison_count": sum(counts.values()), "functions_with_comparisons": len(counts),
        "per_function": counts, "original_bodies_modified_at_comparison": sorted(patched_entries),
        "failure": failure,
    }
    if changed:
        data["status"] = "stale"
    REPORT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in data.items() if k not in {"per_function", "source_sha256", "original_bodies_modified_at_comparison"}}, indent=2))


if __name__ == "__main__":
    main()
