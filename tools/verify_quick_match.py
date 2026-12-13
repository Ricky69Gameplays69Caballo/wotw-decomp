"""Compare native Quick match setup with original GameCube CPU instructions."""
import argparse
import hashlib
import itertools
import json
import random
import struct
import subprocess
from pathlib import Path

from dol import Dol
from native_pc import validate_native_build
from ppc_harness import PowerPCMachine, ROOT, begin_report
from trace_quick_match import QuickInitTrace, QUICK, OBJECT_BYTES, FUNCTIONS
from trace_fonts import GLOBAL
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_PC

FRONT, INPUT, SOUND = 0x81280000, 0x81250000, 0x81290000
STATE_BYTES = 1672
ORDER = list(FUNCTIONS)


def pack(state):
    return (struct.pack(">11I", state["mode"], *state["types"], *state["teams"], state["suffix"], state["popup"]) +
            state["saved"] + struct.pack(">8I", *state["columns"], *state["rows"]) + state["frontend"] +
            struct.pack(">9I", *state["connected"], *state["pressed"], state["update_result"]))


def unpack(data):
    head = struct.unpack_from(">11I", data); cursor = struct.unpack_from(">8I", data, 68)
    tail = struct.unpack_from(">9I", data, 1636)
    return {"mode": head[0], "types": list(head[1:5]), "teams": list(head[5:9]), "suffix": head[9], "popup": head[10],
            "saved": data[44:68], "columns": list(cursor[:4]), "rows": list(cursor[4:]), "frontend": data[100:1636],
            "connected": list(tail[:4]), "pressed": list(tail[4:8]), "update_result": tail[8]}


class LogicTrace:
    def __init__(self, dol):
        self.machine = PowerPCMachine(dol, FUNCTIONS); self.cpu = self.machine.cpu
        self.cpu.hook_add(UC_HOOK_CODE, self.hook)

    def reg(self, n): return self.cpu.reg_read(UC_PPC_REG_3 + n - 3)

    def finish(self, value=0):
        self.cpu.reg_write(UC_PPC_REG_3, value)
        self.cpu.reg_write(UC_PPC_REG_PC, self.cpu.reg_read(UC_PPC_REG_LR))

    def hook(self, cpu, pc, size, user):
        if pc == 0x8000650c:
            player, key = self.reg(5), self.reg(4)
            if self.reg(3) != INPUT or player >= 4 or key not in range(7): raise AssertionError("Unexpected Quick input query")
            self.effects.append([4, player, key]); self.finish(bool(self.state["pressed"][player] & (1 << key)))
        elif pc == 0x800066c8:
            player = self.reg(4)
            if self.reg(3) != INPUT or player >= 4: raise AssertionError("Unexpected Quick connection query")
            self.effects.append([9, player, self.state["connected"][player]]); self.finish(self.state["connected"][player])
        elif pc == 0x8000668c:
            if self.reg(3) != INPUT or self.reg(4) not in (0, 1): raise AssertionError("Unexpected Quick input-mode request")
            self.effects.append([10, self.reg(4), 0]); self.finish()
        elif pc == 0x8007aaac:
            if self.reg(3) != SOUND: raise AssertionError("Unexpected Quick sound manager")
            self.effects.append([5, self.reg(4), 0]); self.finish()
        elif pc == 0x80014408:
            if self.reg(3) != QUICK: raise AssertionError("Unexpected Quick linked-control update")
            self.effects.append([1, 0, 0]); self.finish(11)
        elif pc == 0x8001facc:
            if self.reg(3) != QUICK: raise AssertionError("Unexpected Quick screen control update")
            self.effects.append([11, self.state["update_result"], 0]); self.finish(self.state["update_result"])
        elif pc == 0x8001ecd8 and self.operation == 5:
            self.effects.append([12, 0, 0])  # Execute the complete original pack body.

    def call(self, operation, player, state):
        self.operation, self.state, self.effects = operation, state, []
        data = bytearray(b"\x69" * OBJECT_BYTES)
        struct.pack_into(">I", data, 0x1c, 0x80190fb8)
        data[0xac] = state["mode"]; data[0xaa] = state["suffix"]
        struct.pack_into(">I", data, 0x6454, state["popup"])
        for n in range(4):
            data[0x2f28 + n * 0x90] = state["types"][n]; data[0x3398 + n * 0x90] = state["teams"][n]
        data[0x643c:0x6454] = state["saved"]
        struct.pack_into(">8I", data, 0x641c, *state["columns"], *state["rows"])
        self.cpu.mem_write(QUICK - 16, b"\xa5" * 16 + bytes(data) + b"\x5a" * 16)
        self.cpu.mem_write(FRONT - 16, b"\xaa" * 16 + state["frontend"] + b"\x55" * 16)
        glob = bytearray(b"\x6b" * 0x2d900)
        for at, v in [(0x4fc, INPUT), (0x518, FRONT), (0x2d894, SOUND)]: struct.pack_into(">I", glob, at, v)
        self.cpu.mem_write(GLOBAL - 16, b"\xc3" * 16 + bytes(glob) + b"\x3c" * 16)
        self.cpu.mem_write(0x801a5b44, struct.pack(">I", GLOBAL))
        result = self.machine.call(ORDER[operation], QUICK, player) or 0
        guarded = bytes(self.cpu.mem_read(QUICK - 16, OBJECT_BYTES + 32)); after = guarded[16:-16]
        front = bytes(self.cpu.mem_read(FRONT - 16, 0x620))
        if guarded[:16] != b"\xa5" * 16 or guarded[-16:] != b"\x5a" * 16 or front[:16] != b"\xaa" * 16 or front[-16:] != b"\x55" * 16:
            raise AssertionError("Quick original exceeded object bounds")
        if bytes(self.cpu.mem_read(GLOBAL - 16, len(glob) + 32)) != b"\xc3" * 16 + glob + b"\x3c" * 16:
            raise AssertionError("Quick original changed unmodeled global fields")
        expected = bytearray(data)
        if operation in (1, 5):
            for n in range(4):
                for at in (0, 3, 4): expected[0x643c + n * 6 + at] = after[0x643c + n * 6 + at]
        if operation == 3:
            expected[0x641c + player * 4:0x6420 + player * 4] = after[0x641c + player * 4:0x6420 + player * 4]
            expected[0x642c + player * 4:0x6430 + player * 4] = after[0x642c + player * 4:0x6430 + player * 4]
        if operation == 4:
            expected[0xac] = after[0xac]; expected[0xaa] = after[0xaa]
        if operation == 5: expected[0x6454:0x6458] = after[0x6454:0x6458]
        if after != expected: raise AssertionError("Quick original changed unmodeled object fields")
        if operation in (0, 3, 4) and front[16:-16] != state["frontend"]:
            raise AssertionError("Readiness/cursor/title unexpectedly changed frontend")
        if operation == 2:
            expected_front = bytearray(state["frontend"])
            for n in range(4):
                for at in (0x564, 0x568, 0x56b): expected_front[at + n * 0x17] = front[16 + at + n * 0x17]
            if front[16:-16] != expected_front: raise AssertionError("Restore changed fields beyond the twelve choices")
        return pack({**state, "mode": after[0xac], "suffix": after[0xaa], "popup": struct.unpack_from(">I", after, 0x6454)[0],
                     "saved": after[0x643c:0x6454], "columns": list(struct.unpack_from(">4I", after, 0x641c)),
                     "rows": list(struct.unpack_from(">4I", after, 0x642c)), "frontend": front[16:-16]}), result, self.effects


class NativeQuick:
    def __init__(self, executable):
        self.process = subprocess.Popen([str(executable), "--serve-quick-match"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def raw_call(self, operation, player, data):
        self.process.stdin.write(struct.pack(">2I", operation, player) + data); self.process.stdin.flush()
        header = self.process.stdout.read(12)
        if len(header) != 12: raise AssertionError("Incomplete Quick header")
        status, result, count = struct.unpack(">3I", header)
        if count > 32: raise AssertionError("Unexpected Quick effect count")
        state = self.process.stdout.read(STATE_BYTES)
        effects = [list(struct.unpack(">3I", self.process.stdout.read(12))) for _ in range(count)]
        if len(state) != STATE_BYTES: raise AssertionError("Incomplete Quick state")
        return status, state, result, effects

    def call(self, operation, player, state): return self.raw_call(operation, player, pack(state))

    def close(self):
        self.process.stdin.close(); self.process.wait(timeout=5)
        if self.process.returncode: raise AssertionError(f"Quick server exited with {self.process.returncode}")


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--native-exe", type=Path, required=True); args = parser.parse_args()
    report_path = ROOT / "build/pc/quick-match-verification.json"; begin_report(report_path)
    executable, _, sha256 = validate_native_build(args.native_exe)
    dol = Dol(ROOT / "baserom.dol"); trace, native = LogicTrace(dol), NativeQuick(executable)
    rng = random.Random(0xFE1ECD8); counts = [0] * 6; reasons, destinations = {}, {}; effect_count = 0; digest = hashlib.sha256()

    def fixture(mode=0):
        front = bytearray(rng.randbytes(0x600)); struct.pack_into(">I", front, 0x5d0, 0)
        return {"mode": mode, "types": [0,1,2,2], "teams": [0,1,0,1] if mode == 2 else [0,1,2,3],
                "suffix": rng.randrange(256), "popup": 0, "saved": rng.randbytes(24), "columns": [0,1,2,3], "rows": [1]*4,
                "frontend": bytes(front), "connected": [1,0,0,0], "pressed": [0]*4, "update_result": 11}

    def compare(operation, state, player=0):
        nonlocal effect_count
        expected = trace.call(operation, player, state); status, data, result, effects = native.call(operation, player, state)
        if status or (data, result, effects) != expected:
            (report_path.parent / "quick-match-failure.json").write_text(json.dumps({"operation": operation, "player": player, "status": status,
                "input_hex": pack(state).hex(), "expected_hex": expected[0].hex(), "actual_hex": data.hex(), "expected_result": expected[1],
                "actual_result": result, "expected_effects": expected[2], "actual_effects": effects}, indent=2))
            raise AssertionError("Quick match differs; see quick-match-failure.json")
        counts[operation] += 1; effect_count += len(effects)
        if operation == 0: reasons[str(result)] = reasons.get(str(result), 0) + 1
        if operation == 5: destinations[str(result)] = destinations.get(str(result), 0) + 1
        digest.update(struct.pack(">3I", operation, player, result) + data + b"".join(struct.pack(">3I", *e) for e in effects))
        return unpack(data)

    try:
        # Every normal HUMAN/CPU/OFF layout across all four team IDs. The
        # readiness routine is identical for mode 0/1; exercise both values.
        state = fixture(); normal_layouts = 0
        for types in itertools.product(range(3), repeat=4):
            for teams in itertools.product(range(4), repeat=4):
                state["types"], state["teams"] = list(types), list(teams)
                state["mode"] = normal_layouts & 1; compare(0, state); compare(4, state); normal_layouts += 1
        print(f"Quick normal readiness/title: {normal_layouts} layouts passed", flush=True)
        # All legal tag owner/CPU combinations and two-team assignments.
        # Include type 0 and OFF to check the original's unusual non-CPU test.
        tag_layouts = 0; state = fixture(2)
        for types in itertools.product(range(7), repeat=4):
            for teams in itertools.product(range(2), repeat=4):
                state["types"], state["teams"] = list(types), list(teams); compare(0, state); tag_layouts += 1
        print(f"Quick tag readiness: {tag_layouts} layouts passed", flush=True)
        # Packing covers sparse teams, every slot order, OFF omission, full
        # groups and preserving unrelated bytes. Restore changes only twelve bytes.
        packing_layouts = 0
        partitions = [list(t) for t in itertools.product(range(4), repeat=4)
                      if t[0] == 0 and all(t[n] <= max(t[:n]) + 1 for n in range(1,4))]
        for mode in range(3):
            for types in itertools.product(range(3), repeat=4):
                for teams in partitions:
                    state = fixture(mode); state["types"], state["teams"] = list(types), teams
                    packed = compare(1, state); restored = compare(2, packed); packing_layouts += 1
                    for n in range(4):
                        for at in (0x564,0x568,0x56b):
                            if restored["frontend"][at+n*0x17] != state["frontend"][at+n*0x17]: raise AssertionError("Pack/restore lost a choice")
        for n in range(1024):
            state = fixture(rng.choice([0,1,2,3,127,128,255])); state["types"] = [rng.randrange(256) for _ in range(4)]
            state["teams"] = [rng.randrange(4) for _ in range(4)]; compare(2, compare(1, state)); packing_layouts += 1
        print(f"Quick pack/restore: {packing_layouts} layouts passed", flush=True)
        # Each valid grid cell, every directional mask, each pad and unusual
        # connection statuses. Ordered queries expose short-circuit priorities.
        grid = struct.unpack(">24i", dol.read(0x800f2368,96)); cursor_cases = 0
        for player in range(4):
            for cell, control in enumerate(grid):
                if control == -1: continue
                for mask in range(16):
                    state = fixture(); state["columns"][player] = cell % 4; state["rows"][player] = cell // 4
                    state["connected"][player] = 1; state["pressed"][player] = sum((1 << (k+3)) for k in range(4) if mask & (1 << k))
                    compare(3, state, player); cursor_cases += 1
        for player in range(4):
            for connection in (0,2,0xffffffff):
                state = fixture(); state["connected"][player] = connection; state["pressed"][player] = 0x7f
                compare(3,state,player); cursor_cases += 1
        # Every seven-key mask on every pad: valid, rejected, popup and early-back
        # paths. No fade check exists in this routine; randomized front bytes stay.
        for popup in range(8):
            for player in range(4):
                for mask in range(128):
                    state = fixture(); state["popup"] = popup; state["pressed"][player] = mask
                    front = bytearray(state["frontend"]); struct.pack_into(">I", front, 0x5d0, (mask >> 2) & 1); state["frontend"] = bytes(front)
                    compare(5,state,player)
        for mode in range(3):
            for player in range(4):
                for types in itertools.product(range(7) if mode == 2 else range(3), repeat=2):
                    state = fixture(mode); state["types"] = [types[0],types[1],2,2]
                    state["pressed"][player] = 1; state["teams"] = [0,1,0,1]; compare(5,state,player)
        for mask in range(16):
            state = fixture(); state["pressed"] = [mask]*4; compare(5,state)
        state = fixture(); state["update_result"] = 4; state["pressed"] = [0x7f]*4; compare(5,state)
        for mode in (3,127,128,255):
            state = fixture(mode); compare(0,state); compare(4,state); state["pressed"][0] = 1; compare(5,state)
        # Separate Tournament from the B-button bit, and test an earlier pad's
        # rejected Start followed by a valid Start/back from a later pad.
        for tournament in (0,1,0xffffffff):
            for human in range(4):
                for mode in (0,1,2):
                    state = fixture(mode); state["types"] = [1]*4; state["types"][human] = human+3 if mode==2 else 0
                    state["teams"] = [0,0,1,1] if mode==2 else [0,1,2,3]
                    front = bytearray(state["frontend"]); struct.pack_into(">I",front,0x5d0,tournament); state["frontend"] = bytes(front)
                    state["pressed"][human] = 1; compare(5,state)
                    state["pressed"] = [1]*4; compare(5,state)
                    if human < 3: state["pressed"][human+1] = 4; compare(5,state)
        for n in range(1024):
            state = fixture(n % 3); state["types"] = [rng.randrange(256) for _ in range(4)]
            state["teams"] = [rng.randrange(2 if state["mode"]==2 else 4) for _ in range(4)]
            compare(0,state); compare(4,state)
        # Persisted cursor and Start/popup/back behavior across a sequence.
        state = fixture(); stateful_steps = 1024
        for n in range(stateful_steps):
            if n % 3:
                player = rng.randrange(4); state["connected"] = [1]*4; state["pressed"] = [rng.randrange(128) for _ in range(4)]
                state = compare(3,state,player)
            else:
                state["mode"] = rng.randrange(3); state["teams"] = [rng.randrange(2 if state["mode"]==2 else 4) for _ in range(4)]
                state["types"] = [rng.randrange(7 if state["mode"]==2 else 3) for _ in range(4)]
                state["pressed"] = [rng.randrange(128) for _ in range(4)]; state = compare(5,state)
        # Original constructors/init execute separately for all connection masks.
        # This is extraction evidence, not a claim that init is ported natively.
        construction_cases = 0; snapshot = None
        for mask in range(16):
            connections = tuple(int(mask & (1 << n) != 0) for n in range(4)); initialized = QuickInitTrace(connections)
            memory = initialized.initial_quick
            if [memory[0x2f28+n*0x90] for n in range(4)] != [0 if c else 1 for c in connections]: raise AssertionError("Quick initialization slot policy changed")
            if [memory[0x3398+n*0x90] for n in range(4)] != [0,1,2,3] or struct.unpack_from(">8I",memory,0x641c) != (0,1,2,3,1,1,1,1):
                raise AssertionError("Quick initialization team/cursor policy changed")
            if initialized.grid != list(grid): raise AssertionError("Quick cursor grid changed")
            construction_cases += 1
            if mask == 1: snapshot = initialized
        # Host validation rejects values which would index beyond original
        # tables. Echo full input and emit no effects after any rejection.
        bad = []
        for at, v, op in [(0,256,0),(4,256,1),(20,4,1),(36,256,4),(68,4,3),(68,0xffffffff,3),(84,6,3),(1668,12,5)]:
            b = bytearray(pack(fixture())); struct.pack_into(">I",b,at,v); bad.append((op,0,bytes(b)))
        b = bytearray(pack(fixture())); struct.pack_into(">2I",b,68,1,1); struct.pack_into(">I",b,84,0); bad.append((3,0,bytes(b)))
        b = bytearray(pack(fixture(2))); struct.pack_into(">I",b,20,2); bad.extend([(0,0,bytes(b)),(5,0,bytes(b))])
        bad.extend([(6,0,pack(fixture())),(3,4,pack(fixture()))])
        for op,player,b in bad:
            status,data,result,effects = native.raw_call(op,player,b)
            if status != 1 or data != b or result or effects: raise AssertionError("Malformed Quick request was not atomically rejected")
    finally:
        native.close()
    demo = json.loads(subprocess.check_output([str(executable),"--quick-match-demo"], text=True, creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0)))
    if set(destinations) != {"4","11","12","16"} or set(reasons) != {"0","2","3","4","5","6","7"}:
        raise AssertionError("Quick verification missed a destination or readiness reason")
    if {k:demo[k] for k in ("readiness","destination","team_count","characters","restored_choices")} != {
        "readiness":0,"destination":16,"team_count":2,"characters":[{"character_id":0,"cpu":0,"controller":0,"source_slot":0},
        {"character_id":1,"cpu":1,"controller":99,"source_slot":1}],"restored_choices":[0,1,0,0]}: raise AssertionError("Native Quick demo differs")
    sources = ["tools/verify_quick_match.py","tools/trace_quick_match.py","tools/trace_frontend.py","tools/trace_fonts.py",
               "tools/trace_gmf.py","tools/analyze_startup.py","tools/ppc_harness.py","tools/native_pc.py","tools/dol.py"]
    report = {"status":"passed","dol_sha1":dol.sha1,"executable_sha256":sha256,
              "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
              "data":{"path":"GFX/FE/FE.gmf","sha256":hashlib.sha256((ROOT/"game/assets/files/GFX/FE/FE.gmf").read_bytes()).hexdigest()},
              "functions":{name:hex(address) for name,(address,_) in FUNCTIONS.items()},
              "calls_compared":dict(zip(ORDER,counts)),"total_calls":sum(counts),"normal_layouts":normal_layouts,
              "tag_layouts":tag_layouts,"pack_restore_layouts":packing_layouts,"cursor_cases":cursor_cases,
              "readiness_reasons":reasons,"destination_counts":destinations,"boundary_effects_compared":effect_count,
              "stateful_steps":stateful_steps,"malformed_cases_rejected":len(bad),"original_construction_cases":construction_cases,
              "initial_object_sha256":hashlib.sha256(snapshot.initial_quick).hexdigest(),"initial_texture_labels":snapshot.fe_labels,
              "native_demo_verified":True,"comparison_sha256":digest.hexdigest(),
              "scope":"Six native CPU routines against original PowerPC instructions; top-level process uses explicit linked-control and 0x8001facc update boundaries. Full selection UI/widget update/rendering, controller hardware, match loading and gameplay are not implemented."}
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8"); print(json.dumps(report,indent=2))


if __name__ == "__main__": main()
