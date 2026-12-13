"""Append entries to research/verified_b/manifest.json (replacing same-name entries).
Each argument: 'src|name|addr|spec|ret|size|cases[|opt;opt...]' where opt is 'fma' or key=value (stub, poke, seed, extra)."""
import json, sys
from pathlib import Path
p = Path(__file__).resolve().parents[1] / "research/verified_b/manifest.json"
m = json.loads(p.read_text(encoding="utf-8-sig"))
for a in sys.argv[1:]:
    f = a.split("|")
    e = {"src": f[0], "name": f[1], "addr": f[2], "spec": f[3], "ret": f[4], "size": f[5], "cases": int(f[6])}
    for o in (f[7].split(";") if len(f) > 7 and f[7] else []):
        if o in ("fma", "lowmem"): e[o] = True
        else:
            k, v = o.split("=", 1)
            e[k] = int(v) if k == "seed" else v
    m = [x for x in m if x["name"] != e["name"]] + [e]
p.write_text("[\n" + ",\n".join(" " + json.dumps(x) for x in m) + "\n]\n", encoding="utf-8")
print(len(m), "entries")
