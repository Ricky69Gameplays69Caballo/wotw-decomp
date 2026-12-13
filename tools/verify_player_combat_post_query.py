"""Compare func_8004AFAC's readable post-target-query range path."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_18,
                               UC_PPC_REG_21, UC_PPC_REG_24, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
                               UC_PPC_REG_FPR0, UC_PPC_REG_FPR31)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ENTRY, END = 0x8004B5A0, 0x8004B6CC
SYMBOL = "Func8004AFACPostQueryRangePath"
SELF, OWNER = 0x81620000, 0x81700000
GLOBAL_BASE = 0x80100000
INPUTS, OUTPUT = 0x81800000, 0x81800100
SPECIAL_CHECK = 0x800457A4
FUNCTIONS = {SYMBOL: (ENTRY, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def f32(value):
    return struct.pack(">f", value)


def f32_bits(value):
    return int.from_bytes(f32(value), "big")


def f32_value(bits):
    return struct.unpack(">f", struct.pack(">I", bits & 0xFFFFFFFF))[0]


def float_constant(dol, address):
    return struct.unpack(">f", dol.read(address, 4))[0]


def edge_values(center):
    return (center - 0.125, center, center + 0.125)


def run():
    report_path = ROOT / "build/research/player-combat-post-query-range-verification.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "player_combat_paths")
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    machines = (original, candidate)
    calls = {m: [] for m in machines}
    special_results = {m: 0 for m in machines}
    original_trace = []
    for machine in machines:
        def intercept(cpu, address, size, data, target=machine):
            calls[target].append(cpu.reg_read(UC_PPC_REG_0 + 3))
            cpu.reg_write(UC_PPC_REG_0 + 3, special_results[target])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, intercept,
                             begin=SPECIAL_CHECK, end=SPECIAL_CHECK)
        if machine is original:
            def trace_fragment(cpu, address, size, data):
                original_trace.append(address)
            machine.cpu.hook_add(UC_HOOK_CODE, trace_fragment, begin=ENTRY, end=END)
            def stop_fragment(cpu, address, size, data):
                cpu.reg_write(UC_PPC_REG_PC, STOP)
            machine.cpu.hook_add(UC_HOOK_CODE, stop_fragment, begin=END, end=END)

    rng = random.Random(0x4AFAC5A0)
    c4b00 = float_constant(dol, 0x800F4B00)
    c4b08 = float_constant(dol, 0x800F4B08)
    c4ad0 = float_constant(dol, 0x800F4AD0)
    scenarios = []
    # Systematically cover the nested mode, timer, gate, and range branches.
    for owner_flag in (0, 1):
        for global_flag in (0, 1):
            for special_result in (0, 1):
                for stack_gate in (0, 1):
                    scenarios.append({"owner_flag": owner_flag,
                                      "global_flag": global_flag,
                                      "special_result": special_result,
                                      "stack_gate": stack_gate})
    for _ in range(480):
        scenarios.append({"owner_flag": rng.randrange(2),
                          "global_flag": rng.randrange(2),
                          "special_result": rng.randrange(2),
                          "stack_gate": rng.randrange(2)})

    details = []
    for case_index, scenario in enumerate(scenarios):
        self_bytes = bytearray(rng.randrange(256) for _ in range(0x400))
        owner_bytes = bytearray(rng.randrange(256) for _ in range(0x8900))
        query_result = (0, 1, 0xFFFFFFFF, rng.getrandbits(32))[case_index % 4]
        initial_flag = case_index & 1
        special_result = scenario["special_result"]
        frame_rate = (30, 50, 60, 120)[case_index % 4]
        owner_timer = edge_values(c4ad0)[case_index % 3]
        scan_timer = edge_values(c4b08)[(case_index // 4) % 3]
        global_threshold = edge_values(c4b00)[(case_index // 12) % 3]
        signed_index = (-128, -1, 0, 1, 63, 127)[case_index % 6]
        target_threshold = rng.choice((c4ad0 - 1.0, c4ad0, c4ad0 + 1.0,
                                       float(signed_index), c4b00, c4b08))
        attack_range = rng.choice((1.0, float(frame_rate * 3 - 1),
                                   float(frame_rate * 3), float(frame_rate * 3 + 1)))
        self_bytes[0x2E1] = signed_index & 0xFF
        self_bytes[0x2F8:0x2FC] = f32(scan_timer)
        self_bytes[0x150:0x154] = f32(owner_timer)
        self_bytes[0x8C:0x90] = f32(target_threshold)
        self_bytes[0x34:0x38] = f32(attack_range)
        self_bytes[0x64:0x68] = struct.pack(">I", OWNER)
        owner_bytes[0x87D8:0x87DC] = struct.pack(">I", scenario["owner_flag"])
        for machine in machines:
            cpu = machine.cpu
            cpu.mem_write(SELF, bytes(self_bytes))
            cpu.mem_write(OWNER, bytes(owner_bytes))
            cpu.mem_write(GLOBAL_BASE - 0x7828,
                          struct.pack(">I", scenario["global_flag"]))
            cpu.mem_write(GLOBAL_BASE - 0x7838, f32(global_threshold))
            cpu.mem_write(0x800FC960, struct.pack(">I", frame_rate))
            cpu.mem_write(STACK + 0x7C, struct.pack(">I", scenario["stack_gate"]))
            cpu.mem_write(INPUTS, struct.pack(">IIIII", SELF, GLOBAL_BASE,
                                               query_result, scenario["stack_gate"],
                                               initial_flag))
            cpu.mem_write(OUTPUT, bytes(12))
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register,
                              (0x9E3779B9 * (register + 1 + case_index)) & 0xFFFFFFFF)
                cpu.reg_write(UC_PPC_REG_FPR0 + register,
                              (0x3FF0000000000000 + register + case_index) & 0xFFFFFFFFFFFFFFFF)
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_31, SELF)
            cpu.reg_write(UC_PPC_REG_21, GLOBAL_BASE)
            cpu.reg_write(UC_PPC_REG_18, initial_flag)
            cpu.reg_write(UC_PPC_REG_0 + 3, query_result)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            special_results[machine] = special_result
            calls[machine].clear()
        original_trace.clear()

        original.cpu.emu_start(ENTRY, STOP, count=10000)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 3, INPUTS)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 4, special_result)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 5, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[SYMBOL], STOP, count=10000)

        expected_helper_calls = []
        if scenario["owner_flag"] == 0 and scenario["global_flag"] == 0:
            expected_helper_calls = [GLOBAL_BASE - 0x7890]
        if calls[original] != calls[candidate] or calls[original] != expected_helper_calls:
            raise AssertionError({"case": case_index, "scenario": scenario,
                                  "expected_helper_calls": [hex(x) for x in expected_helper_calls],
                                  "original": [hex(x) for x in calls[original]],
                                  "candidate": [hex(x) for x in calls[candidate]]})
        candidate_threshold_bits, candidate_range, candidate_query = struct.unpack(">fII", candidate.cpu.mem_read(OUTPUT, 12))
        original_threshold_raw = original.cpu.reg_read(UC_PPC_REG_FPR31)
        original_threshold = struct.unpack(">d", struct.pack(">Q", original_threshold_raw))[0]
        original_threshold_bits = f32_bits(original_threshold)
        if original_threshold_bits != f32_bits(candidate_threshold_bits):
            raise AssertionError({"case": case_index, "threshold_original": hex(original_threshold_bits),
                                  "threshold_candidate": hex(f32_bits(candidate_threshold_bits)),
                                  "output_bytes": candidate.cpu.mem_read(OUTPUT, 12).hex(),
                                  "scenario": scenario, "stack_gate": scenario["stack_gate"],
                                  "signed_index": signed_index,
                                  "global_threshold": global_threshold,
                                  "special_calls": [hex(x) for x in calls[original]],
                                  "trace": [hex(x) for x in original_trace]})
        original_range = original.cpu.reg_read(UC_PPC_REG_18)
        original_query = original.cpu.reg_read(UC_PPC_REG_24)
        if original_range != candidate_range or original_query != candidate_query:
            raise AssertionError({"case": case_index, "range": [original_range, candidate_range],
                                  "query_result": [hex(original_query), hex(candidate_query)],
                                  "scenario": scenario, "initial_flag": initial_flag,
                                  "current_range": target_threshold, "attack_range": attack_range,
                                  "threshold": candidate_threshold_bits})
        if original.cpu.mem_read(SELF, 0x400) != candidate.cpu.mem_read(SELF, 0x400):
            raise AssertionError({"case": case_index, "instance": "memory mismatch"})
        if original.cpu.reg_read(UC_PPC_REG_1) != STACK or candidate.cpu.reg_read(UC_PPC_REG_1) != STACK:
            raise AssertionError({"case": case_index, "stack": "not restored"})
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP or candidate.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": case_index, "return": "did not stop at fragment boundary"})
        details.append({"case": case_index, **scenario,
                        "fps": frame_rate, "signed_index": signed_index,
                        "threshold_bits": hex(f32_bits(candidate_threshold_bits)),
                        "range_flag": candidate_range,
                        "special_helper_calls": len(calls[original])})

    inputs = ["research/player_combat_paths.cpp", "tools/verify_player_combat_post_query.py",
              "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json",
              "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "candidate_symbol": SYMBOL, "candidate_address": candidate.symbols[SYMBOL],
              "original_entry": ENTRY, "original_stop_before_target_dispatch": END,
              "cases": len(details), "cases_detail": details, "path_only": True,
              "function_inventory_credit": False, "byte_coverage_credit": 0,
              "scope": "Compares the readable func_8004AFAC post-query segment at 0x8004B5A0-0x8004B6CC: mode-dependent target threshold, timer gates, special-mode helper call, range-versus-frame-rate flag, query result propagation, and instance/stack state. func_800457A4 is intercepted as a separate dependency.",
              "source_sha256": {p: sha(ROOT / p) for p in inputs},
              "elf_path": "build/research/player_combat_paths.elf",
              "elf_sha256": sha(elf)}
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(details), "report": str(report_path)}, indent=2))


if __name__ == "__main__":
    run()
