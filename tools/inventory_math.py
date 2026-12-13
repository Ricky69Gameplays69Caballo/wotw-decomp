import json

with open("research/FULL_GAME_PROGRESS.json", "r") as f:
    data = json.load(f)

funcs = []
for fn in data["functions"]:
    addr = fn["address"]
    if isinstance(addr, str):
        addr = int(addr, 16)
    if 0x8000445C <= addr < 0x80005000:
        funcs.append(fn)
for fn in funcs:
    print(f"{fn['address_hex']} {fn['size']:>5} {fn.get('status','')} {fn['name']}")
