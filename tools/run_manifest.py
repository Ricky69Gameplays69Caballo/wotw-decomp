"""Run every entry of research/verified_b/manifest.json through diffcheck.py and write build/research/verified_b_results.json.
Entry keys: src, name, addr, spec, ret (gpr|gpr2|fpr|none), size, cases, stub, poke, seed."""
import hashlib, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "research/verified_b/manifest.json").read_text(encoding="utf-8-sig"))
only = sys.argv[1:]
results = []
for e in manifest:
    if only and e["name"] not in only:
        continue
    cmd = [sys.executable, str(ROOT / "tools/diffcheck.py"), str(ROOT / "research/verified_b" / e["src"]), e.get("sym", e["name"]), e["addr"],
           e.get("spec", ""), "--ret", e.get("ret", "gpr"), "--cases", str(e.get("cases", 300)), "--size", e["size"]]
    if e.get("fma"):
        cmd += ["--fma"]
    if e.get("lowmem"):
        cmd += ["--lowmem"]
    if e.get("cr1"):
        cmd += ["--cr1"]
    if e.get("stackptrs"):
        cmd += ["--stackptrs"]
    if e.get("efb"):
        cmd += ["--efb"]
    if e.get("k1"):
        cmd += ["--k1"]
    for key in ("stub", "poke", "seed", "extra", "origregs", "setup", "mmio", "alias", "budget"):
        if key in e:
            cmd += ["--" + key, str(ROOT / "research/verified_b" / e[key]) if key in ("setup", "mmio") else str(e[key])]
    p = subprocess.run(cmd, capture_output=True, text=True)
    last = (p.stdout.strip().splitlines() or ["{}"])[-1]
    try:
        r = json.loads(last)
    except Exception:
        r = {"status": "error", "output": last[:200]}
    r["name"] = e["name"]
    r["sym"] = e.get("sym", e["name"])
    r["addr"] = e["addr"]
    r["size"] = e["size"]
    r["src"] = "research/verified_b/" + e["src"]
    # Hashes let the inventory builder refuse a pass once the source, setup or harness changes.
    hashed = [r["src"], "tools/diffcheck.py", "tools/ppc_harness.py"] + \
        ["research/verified_b/" + e[k] for k in ("setup", "mmio") if k in e]
    r["source_sha256"] = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in hashed}
    results.append(r)
    print(r["name"], r.get("status"), r.get("cases"), r.get("instructions_covered"), flush=True)
out = ROOT / "build/research/verified_b_results.json"
out.parent.mkdir(parents=True, exist_ok=True)
if only and out.exists():
    # A partial run updates its entries in the previous full results instead of replacing them.
    fresh = {r["name"]: r for r in results}
    old = json.loads(out.read_text())
    results = [fresh.pop(r["name"], r) for r in old] + list(fresh.values())
out.write_text(json.dumps(results, indent=1))
print(sum(r.get("status") == "passed" for r in results), "of", len(results), "passed")

