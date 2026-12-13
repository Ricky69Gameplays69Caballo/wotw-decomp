"""Compare Quick selection controls with execution of the original DOL."""
import argparse
import copy
import hashlib
import itertools
import json
import random
import struct
import subprocess
from pathlib import Path

from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from trace_fonts import GLOBAL
from trace_quick_match import QuickInitTrace, QUICK, OBJECT_BYTES
from verify_quick_match import LogicTrace, pack as pack_match, unpack as unpack_match
from verify_quick_match import FRONT, INPUT, SOUND

FUNCTIONS = {"disconnect": (0x8001fd74, None), "select_grid": (0x80020234, None),
             "position_marker": (0x800204ac, None), "refresh_grid": (0x80020130, None),
             "readiness_label": (0x8001fc18, None), "update": (0x8001facc, "gpr"),
             "process": (0x8001ea6c, "gpr")}
ORDER = list(FUNCTIONS)
STATE_BYTES = 4360
FIELDS = [(0x44, "I"), (0x48, "I"), (0x50, "I"), (0x4c, "I"), (0x3c, "I"),
          (0x40, "I"), (0x7c, "H"), (0x8a, "B"), (0x54, "I"), (0x58, "I"),
          (0x5c, "I"), (0x60, "I"), (0x64, "I")]


def control_fields(data, offset):
    return [struct.unpack_from(">" + kind, data, offset + at)[0] for at, kind in FIELDS]


def pack(state):
    return (pack_match(state["match"]) + struct.pack(">5I", *state["current"], state["per_player"]) +
            b"".join(struct.pack(">13I", *c) for c in state["controls"]) + struct.pack(">4I", *state["widget_results"]))


def unpack(data):
    cursor = struct.unpack_from(">5I", data, 1672)
    return {"match": unpack_match(data[:1672]), "current": list(cursor[:4]), "per_player": cursor[4],
            "controls": [list(struct.unpack_from(">13I", data, 1692 + n * 52)) for n in range(51)],
            "widget_results": list(struct.unpack_from(">4I", data, 4344))}


class SelectionTrace(LogicTrace):
    def prepare_object(self, data, state): pass
    def extract_object(self, after, output): pass
    def extra_writes(self, operation): return set()
    def invoke(self, operation, player):
        return self.machine.call(ORDER[operation], QUICK, player) or 0

    def __init__(self, dol, snapshot):
        self.snapshot = snapshot
        self.offsets = []
        node = struct.unpack_from(">I", snapshot.initial_quick, 0x10)[0]
        while node:
            offset = node - QUICK
            if offset in self.offsets: raise AssertionError("Original Quick chain is cyclic")
            self.offsets.append(offset)
            node = struct.unpack_from(">I", snapshot.initial_quick, offset + 0x68)[0]
        if len(self.offsets) != 51: raise AssertionError("Unexpected original Quick control count")
        super().__init__(dol)
        self.machine.functions.update(FUNCTIONS)
        self.machine.symbols.update({n: v[0] for n, v in FUNCTIONS.items()})

    def hook(self, cpu, pc, size, user):
        if pc == 0x8001facc: return  # Execute the real control update body.
        if pc == 0x80020978:
            player = self.reg(4)
            if self.reg(3) != QUICK or player >= 4: raise AssertionError("Unexpected Quick widget input")
            result = self.selection_state["widget_results"][player]
            self.effects.append([13, player, result]); self.finish(result)
        elif pc == 0x8001ecd8:
            self.effects.append([12, 0, 0])  # Execute original packing.
        else:
            super().hook(cpu, pc, size, user)

    def call(self, operation, player, state):
        self.operation, self.selection_state, self.state, self.effects = operation, state, state["match"], []
        match = state["match"]; data = bytearray(self.snapshot.initial_quick)
        struct.pack_into(">4I", data, 0, *[0 if n == 0xffffffff else QUICK + self.offsets[n] for n in state["current"]])
        struct.pack_into(">I", data, 0x18, state["per_player"])
        data[0xac], data[0xaa] = match["mode"], match["suffix"]
        struct.pack_into(">I", data, 0x6454, match["popup"])
        for n in range(4):
            data[0x2f28 + n * 0x90] = match["types"][n]
            data[0x3398 + n * 0x90] = match["teams"][n]
        data[0x643c:0x6454] = match["saved"]
        struct.pack_into(">8I", data, 0x641c, *match["columns"], *match["rows"])
        for n, offset in enumerate(self.offsets):
            for (at, kind), value in zip(FIELDS, state["controls"][n]):
                struct.pack_into(">" + kind, data, offset + at, value)
        self.prepare_object(data, state)
        self.cpu.mem_write(QUICK - 16, b"\xa5" * 16 + data + b"\x5a" * 16)
        self.cpu.mem_write(FRONT - 16, b"\xaa" * 16 + match["frontend"] + b"\x55" * 16)
        glob = bytearray(b"\x6b" * 0x2d900)
        for at, value in [(0x4fc, INPUT), (0x518, FRONT), (0x2d894, SOUND)]: struct.pack_into(">I", glob, at, value)
        self.cpu.mem_write(GLOBAL - 16, b"\xc3" * 16 + glob + b"\x3c" * 16)
        self.cpu.mem_write(0x801a5b44, struct.pack(">I", GLOBAL))
        result = self.invoke(operation, player)
        guarded = bytes(self.cpu.mem_read(QUICK - 16, OBJECT_BYTES + 32)); after = guarded[16:-16]
        front = bytes(self.cpu.mem_read(FRONT - 16, 0x620))
        if guarded[:16] != b"\xa5" * 16 or guarded[-16:] != b"\x5a" * 16 or front[:16] != b"\xaa" * 16 or front[-16:] != b"\x55" * 16:
            raise AssertionError("Quick selection exceeded object bounds")
        if bytes(self.cpu.mem_read(GLOBAL - 16, len(glob) + 32)) != b"\xc3" * 16 + glob + b"\x3c" * 16:
            raise AssertionError("Quick selection changed an unmodeled global")
        output = copy.deepcopy(state); out = output["match"]
        output["current"] = []
        for address in struct.unpack_from(">4I", after):
            if address and address - QUICK not in self.offsets: raise AssertionError("Quick selected a foreign control")
            output["current"].append(self.offsets.index(address - QUICK) if address else 0xffffffff)
        output["per_player"] = struct.unpack_from(">I", after, 0x18)[0]
        output["controls"] = [control_fields(after, offset) for offset in self.offsets]
        out["mode"], out["suffix"] = after[0xac], after[0xaa]
        out["types"] = [after[0x2f28 + n * 0x90] for n in range(4)]
        out["teams"] = [after[0x3398 + n * 0x90] for n in range(4)]
        out["columns"], out["rows"] = list(struct.unpack_from(">4I", after, 0x641c)), list(struct.unpack_from(">4I", after, 0x642c))
        out["saved"], out["popup"], out["frontend"] = after[0x643c:0x6454], struct.unpack_from(">I", after, 0x6454)[0], front[16:-16]
        self.extract_object(after, output)
        # Full object checking: only these original routine-specific writes are allowed.
        allowed = set()
        def allow(at, length): allowed.update(range(at, at + length))
        if operation in (0, 5, 6):
            for n in range(4):
                allow(0x641c + n * 4, 4); allow(0x642c + n * 4, 4)
                allow(0x2f28 + n * 0x90, 1); allow(0x2f26 + n * 0x90, 1)
                allow(0x61e0 + n * 0xa0, 4)
        if operation in (0, 1, 3, 5, 6):
            for offset in self.offsets: allow(offset + 0x4c, 4)
        if operation in (1, 3, 5, 6): allow(0, 16)
        if operation in (2, 3, 5, 6):
            for n in range(4): allow(0x61d8 + n * 0xa0, 8)
        if operation in (4, 5, 6): allow(0x6164, 4); allow(0x6168, 16)
        if operation in (5, 6): allow(0xac, 1); allow(0xaa, 1)
        if operation == 6:
            allow(0x6454, 4)
            for n in range(4):
                for at in (0, 3, 4): allow(0x643c + n * 6 + at, 1)
        allowed.update(self.extra_writes(operation))
        if any(a != b and n not in allowed for n, (a, b) in enumerate(zip(data, after))):
            raise AssertionError("Quick selection changed an unmodeled object byte")
        if operation != 6 and front[16:-16] != match["frontend"]:
            raise AssertionError("Quick selection unexpectedly changed frontend state")
        return pack(output), result, self.effects


class NativeSelection:
    def __init__(self, executable):
        self.process = subprocess.Popen([str(executable), "--serve-quick-selection"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def call(self, operation, player, data):
        self.process.stdin.write(struct.pack(">2I", operation, player) + data); self.process.stdin.flush()
        response = self.process.stdout.read(STATE_BYTES + 12)
        if len(response) != STATE_BYTES + 12: raise RuntimeError("Incomplete native selection response")
        status, result, count = struct.unpack_from(">3I", response)
        events = self.process.stdout.read(count * 12)
        if len(events) != count * 12: raise RuntimeError("Incomplete native selection effects")
        return status, response[12:], result, [list(e) for e in struct.iter_unpack(">3I", events)]

    def close(self):
        self.process.stdin.close(); self.process.wait(timeout=5)
        if self.process.returncode: raise RuntimeError(f"Native selection exited {self.process.returncode}")


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--native-exe", type=Path, required=True)
    args = parser.parse_args(); report_path = ROOT / "build/pc/quick-selection-verification.json"; begin_report(report_path)
    executable, _, sha256 = validate_native_build(args.native_exe)
    dol = Dol(ROOT / "baserom.dol"); snapshot = QuickInitTrace(); original = SelectionTrace(dol, snapshot)
    native = NativeSelection(executable); rng = random.Random(0xFE20130); digest = hashlib.sha256()
    counts = [0] * len(ORDER); effects_count = 0; destinations = {}; marker_cases = 0; disconnect_cases = 0
    cells = [(n % 4, n // 4) for n, value in enumerate(snapshot.grid) if value >= 0]

    def fixture(mode=0):
        front = bytearray(rng.randbytes(0x600)); struct.pack_into(">I", front, 0x5d0, 0)
        match = {"mode":mode,"types":[0,1,2,2],"teams":[0,1,0,1] if mode == 2 else [0,1,2,3],
                 "suffix":snapshot.initial_quick[0xaa],"popup":0,"saved":rng.randbytes(24),
                 "columns":[0,1,2,3],"rows":[1]*4,"frontend":bytes(front),"connected":[1]*4,
                 "pressed":[0]*4,"update_result":11}
        return {"match":match,"current":[5,10,15,20],"per_player":1,
                "controls":[control_fields(snapshot.initial_quick, offset) for offset in original.offsets],
                "widget_results":[11]*4}

    def compare(operation, state, player=0):
        nonlocal effects_count
        before = pack(state); expected, expected_result, expected_effects = original.call(operation, player, state)
        status, actual, result, effects = native.call(operation, player, before)
        if status or (actual, result, effects) != (expected, expected_result, expected_effects):
            differences = [{"offset":n,"expected":e,"actual":a} for n,(e,a) in enumerate(zip(expected,actual)) if e != a]
            failure = {"operation":ORDER[operation],"player":player,"input_hex":before.hex(),
                       "differences":differences[:80],"expected_result":expected_result,"result":result,
                       "expected_effects":expected_effects,"effects":effects,"status":status}
            (report_path.parent / "quick-selection-failure.json").write_text(json.dumps(failure,indent=2)+"\n")
            raise AssertionError("Quick selection differs; see quick-selection-failure.json")
        counts[operation] += 1; effects_count += len(effects)
        if operation >= 5: destinations[str(result)] = destinations.get(str(result),0)+1
        digest.update(struct.pack(">2I",operation,player)+before+actual+struct.pack(">I",result))
        for event in effects: digest.update(struct.pack(">3I",*event))
        return unpack(actual)

    try:
        # Every grid target, pad and eligibility combination. Shared selection
        # clears the full 51-node chain, including non-grid controls.
        for player,(column,row),per_player,enabled in itertools.product(range(4),cells,(0,1),(0,1)):
            state=fixture(); state["match"]["columns"][player]=column; state["match"]["rows"][player]=row
            state["per_player"]=per_player
            for c in state["controls"]: c[1]=enabled; c[0]=rng.getrandbits(1); c[2]=rng.getrandbits(1); c[3]=rng.getrandbits(32)
            state["current"]=[rng.randrange(51) for _ in range(4)]; compare(1,state,player)
        # Bit-exact marker positions for all controls, null pointers, both
        # mode alignments, and random finite float positions.
        for player,current,variant in itertools.product(range(4),range(52),range(12)):
            state=fixture(); state["current"][player]=current if current<51 else 0xffffffff
            for c in state["controls"]:
                c[4]=struct.unpack(">I",struct.pack(">f",rng.uniform(-2,2)))[0]
                c[5]=struct.unpack(">I",struct.pack(">f",rng.uniform(-2,2)))[0]; c[6]=variant&2
            compare(2,state,player); marker_cases+=1
        # Every type byte and connection mask, with null/shared selections.
        for mask,type_value in itertools.product(range(16),range(256)):
            state=fixture(2 if type_value%2 else 0); state["match"]["types"]=[type_value]*4
            state["match"]["connected"]=[1 if mask&(1<<n) else 0 for n in range(4)]
            state["current"]=[rng.choice([0xffffffff,4,10]) for _ in range(4)]; state["per_player"]=type_value%2
            for n in range(4): state["match"]["columns"][n],state["match"]["rows"][n]=rng.choice(cells)
            compare(0,state); disconnect_cases+=1
        for statuses in itertools.product((0,1,2,0xffffffff),repeat=4):
            state=fixture(); state["match"]["connected"]=list(statuses); compare(0,state); disconnect_cases+=1
        for player,(column,row),mask in itertools.product(range(4),cells,range(16)):
            state=fixture(); state["match"]["columns"]=[column]*4; state["match"]["rows"]=[row]*4
            state["match"]["pressed"][player]=(mask&1)<<3|(mask&2)<<3|(mask&4)<<4|(mask&8)<<2
            state["match"]["connected"]=[rng.choice((0,1,2)) for _ in range(4)]; state["match"]["connected"][player]=1
            state["per_player"]=mask%2; compare(3,state,player)
        for mode in (0,1,2,3,255):
            for trial in range(512):
                state=fixture(mode); state["match"]["types"]=[rng.randrange(7) for _ in range(4)]
                state["match"]["teams"]=[rng.randrange(2 if mode==2 else 4) for _ in range(4)]; compare(4,state)
        for stop_pad in range(5):
            for trial in range(256):
                state=fixture(trial%3); state["match"]["types"]=[rng.randrange(7) for _ in range(4)]
                state["match"]["teams"]=[rng.randrange(2 if trial%3==2 else 4) for _ in range(4)]
                state["match"]["connected"]=[rng.choice((0,1,2,0xffffffff)) for _ in range(4)]
                state["match"]["pressed"]=[rng.randrange(128) for _ in range(4)]; state["per_player"]=trial%2
                if stop_pad<4: state["widget_results"][stop_pad]=4
                compare(5,state); compare(6,state)
        stateful_steps=1024; state=fixture()
        for trial in range(stateful_steps):
            state["match"]["connected"]=[rng.choice((0,1,2)) for _ in range(4)]
            state["match"]["pressed"]=[rng.randrange(128) for _ in range(4)]
            if trial%31==0:
                state["match"]["mode"]=rng.randrange(3)
                state["match"]["teams"]=[rng.randrange(2 if state["match"]["mode"]==2 else 4) for _ in range(4)]
                state["match"]["types"]=[rng.randrange(7) for _ in range(4)]
            state=compare(6 if trial%3 else 5,state)
        # Start/tournament and modal paths execute the real update and pack.
        for tournament,player,popup in itertools.product((0,1),range(4),range(8)):
            state=fixture(); front=bytearray(state["match"]["frontend"]); struct.pack_into(">I",front,0x5d0,tournament)
            state["match"]["frontend"]=bytes(front); state["match"]["popup"]=popup
            state["match"]["pressed"][player]=2 if popup else 1; compare(6,state)
        rejected=[]; good=pack(fixture())
        for at,value in [(0,256),(20,4),(68,4),(84,6),(1672,51),(1692+16,0x7fc00000),
                         (1692+20,0x7f800000),(1692+24,65536),(1692+28,256),(1692+4*52+28,1)]:
            bad=bytearray(good); struct.pack_into(">I",bad,at,value); rejected.append((0,0,bytes(bad)))
        bad=bytearray(good); struct.pack_into(">I",bad,4344,16); rejected.append((5,0,bytes(bad)))
        bad=bytearray(good); struct.pack_into(">I",bad,20,2); struct.pack_into(">I",bad,0,2); rejected.append((4,0,bytes(bad)))
        rejected += [(7,0,good),(0,4,good)]
        for op,player,data in rejected:
            status,echoed,result,effects=native.call(op,player,data)
            if (status,echoed,result,effects)!=(1,data,0,[]): raise AssertionError("Malformed request was not atomically rejected")
    finally:
        native.close()
    if set(destinations)!={"4","11","12","16"}: raise AssertionError("Selection verification missed a destination")
    sources=["tools/verify_quick_selection.py","tools/verify_quick_match.py","tools/trace_quick_match.py",
             "tools/trace_frontend.py","tools/trace_fonts.py","tools/trace_gmf.py","tools/analyze_startup.py",
             "tools/ppc_harness.py","tools/native_pc.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"executable_sha256":sha256,
            "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
            "data":{"path":"GFX/FE/FE.gmf","sha256":hashlib.sha256((ROOT/"game/assets/files/GFX/FE/FE.gmf").read_bytes()).hexdigest()},
            "functions":{name:hex(address) for name,(address,_) in FUNCTIONS.items()},
            "calls_compared":dict(zip(ORDER,counts)),"total_calls":sum(counts),"control_count":51,
            "original_control_offsets":original.offsets,"marker_cases":marker_cases,"disconnect_cases":disconnect_cases,
            "destination_counts":destinations,"boundary_effects_compared":effects_count,"stateful_steps":stateful_steps,
            "malformed_cases_rejected":len(rejected),"comparison_sha256":digest.hexdigest(),
            "initial_object_sha256":hashlib.sha256(snapshot.initial_quick).hexdigest(),
            "scope":"Six selection/update routines and integrated process against original PowerPC instructions. Full 51-control selections, disconnect state, marker positions and readiness colors checked. 0x80020978 widget input and linked-control animation walker remain explicit boundaries; full selection rendering, hardware controllers, audio playback and gameplay pending."}
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8"); print(json.dumps(report,indent=2))


if __name__=="__main__": main()
