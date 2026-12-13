"""Fail closed on stale or incomplete renderer / engine verification evidence."""
import hashlib
import json


def ingest_engine_evidence(root, by_name, by_address):
    relative_report = "build/research/engine-verification.json"
    path = root / relative_report
    if not path.exists():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    hashes = data.get("sha256", {})
    required = {"baserom.dol", "research/engine_candidates.cpp", "include/types.h",
                "tools/verify_engine.py", "tools/ppc_harness.py", "tools/dol.py",
                "tools/engine_paired_memory.py",
                "build/research/engine_candidates.o", "build/research/engine_candidates.elf",
                "research/engine.ld"}
    registries = sorted((root / "research").glob("engine_batch_*.json"))
    required.update(str(p.relative_to(root)).replace("\\", "/") for p in registries)
    if data.get("status") != "passed" or not required.issubset(hashes):
        return
    for relative, sha in hashes.items():
        candidate = (root / relative).resolve()
        if not candidate.is_relative_to(root.resolve()) or not candidate.is_file():
            return
        if hashlib.sha256(candidate.read_bytes()).hexdigest() != sha:
            return
    registry = [row for p in registries for row in json.loads(p.read_text())]
    if data.get("functions") != registry or data.get("function_count") != len(registry):
        return
    for row in registry:
        name, address = row["name"], row["address"]
        calls = data.get("per_function", {}).get(name, 0)
        if calls <= 0:
            continue
        entry = {"name": name, "address": address, "suite": "engine", "calls": calls,
                 "report": relative_report}
        if row.get("dependencies"):
            entry["dependencies"] = list(row["dependencies"])
        paired_count = data.get("original_paired_instruction_counts", {}).get(name, 0)
        if paired_count:
            entry["instruction_model"] = data.get("paired_memory_model", {})
            entry["modeled_original_instruction_count"] = paired_count
        by_name[name] = entry
        by_address[address] = entry
