"""Differentially test thin resource-I/O wrappers with controlled SDK services."""
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess

from elftools.elf.elffile import ELFFile
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools
from build_player_verification import build_player_verification
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
                               UC_PPC_REG_FPR1, UC_PPC_REG_FPR2, UC_PPC_REG_FPR3)

FUNCTIONS = {"func_8000C648": (0x8000C648, "gpr"),
             "func_8000C684": (0x8000C684, "gpr"),
             "APP_GetBytesFromMemory__FPvi": (0x8000C0D0, None),
             "func_8000C14C": (0x8000C14C, None),
             "func_8000C498": (0x8000C498, "gpr"),
             "func_8000C574": (0x8000C574, "gpr"),
             "APP_FastLoadFromCD__FPcb": (0x8000C36C, "gpr"),
             "APP_LoadBAD__FP7PSR_BADPc": (0x8000C314, "gpr"),
             "APP_LoadGDS__FP7PSR_GDSPc": (0x8000C440, "gpr"),
             "APP_LoadGDSFromMemory__FP7PSR_GDSPv": (0x8000C114, None),
             "APP_LoadBADFromMemory__FP7PSR_BADPv": (0x8000C1A4, None),
             "func_8000C534": (0x8000C534, "gpr"),
             "APP_WidescreenMode__Fb": (0x8000C6A4, None)}
SCE_READ = 0x800C7648
SCE_CLOSE = 0x800C75D8
DESTINATION = 0x81650000
MEMORY_CURSOR = 0x80194BA8
SOURCE_BYTES = 0x81651000
COPY_DESTINATION = 0x81652000
RESOURCE_CURSOR = 0x80194BA8
RESOURCE_OBJECT = 0x81653000
RESOURCE_MEMORY = 0x81654000
PARSER_HELPERS = {0x800B269C: "PSR_ReadGDS", 0x800AE250: "PSR_ReadBAD"}
PATH_CONVERTER = 0x8000C1DC
PATH_INPUT = 0x81656000
PATH_DESTINATION = 0x81657000
CONVERTED_PATH = b"actors\\converted\\model.bin\x00"
PROJECTION_HELPER = 0x800B879C
GDS_RECORD_READER = 0x800B26C4
TEMP_HEAP_RESET = 0x8000F4B4
FAST_LOAD = 0x8000C36C
SCE_OPEN = 0x800C7444
SCE_LSEEK = 0x800C76A0
GAME_GLOBAL_PTR = 0x801A5B44
GAME_GLOBAL_FIXTURE = 0x8165A000
RESOURCE_MANAGER_FIXTURE = 0x8165B000
DISPATCH_FIXTURE = 0x8165C000
RESOURCE_LOOKUP = 0x8165D000
RESOURCE_CACHE_READ = 0x8000A338
FASTLOAD_CACHE_READ = 0x8000A28C
APP_MALLOC = 0x8000F3B8
APP_TEMP_MALLOC = 0x8000F468
ALLOC_RESULT = 0x8165E000
REPORT = ROOT / "build/research/resource-io-wrappers-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def elf_function_bytes(path, name):
    with Path(path).open("rb") as stream:
        image = ELFFile(stream)
        symbols = image.get_section_by_name(".symtab")
        symbol = next(item for item in symbols.iter_symbols() if item.name == name)
        address, size = symbol["st_value"], symbol["st_size"]
        for segment in image.iter_segments():
            if segment["p_type"] != "PT_LOAD":
                continue
            start = segment["p_vaddr"]
            data = segment.data()
            if start <= address and address + size <= start + len(data):
                offset = address - start
                return address, data[offset:offset + size]
    raise RuntimeError(f"could not extract candidate function body: {name}")


def compile_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/engine_io_candidates.cpp"
    obj = out / "resource_io_engine_candidates.o"
    elf = out / "resource_io_test_candidates.elf"
    shared_linker_script = ROOT / "research/player.ld"
    resource_linker_script = out / "resource_io_verification.ld"
    script_text = shared_linker_script.read_text(encoding="utf-8")
    for line in ("APP_LoadGDS__FP7PSR_GDSPc = 0x8000C440;",
                 "PROVIDE(APP_LoadBAD__FP7PSR_BADPc = 0x8000C314);"):
        if line not in script_text:
            raise RuntimeError(f"expected resource wrapper alias missing from linker script: {line}")
        script_text = script_text.replace(line, "")
    resource_linker_script.write_text(script_text, encoding="utf-8")
    build_player_verification()
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "resource-io-zig-global-cache"),
                         ("ZIG_LOCAL_CACHE_DIR", "resource-io-zig-local-cache")):
        cache = ROOT / "build" / dirname
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(resource_linker_script),
        "--unresolved-symbols=ignore-all", f"--defsym=sceRead=0x{SCE_READ:X}",
        "--defsym=PSR_ReadGDS=0x800B269C", "--defsym=PSR_ReadBAD=0x800AE250",
        "--defsym=func_8000C1DC=0x8000C1DC",
        f"--defsym=func_800B26C4=0x{GDS_RECORD_READER:X}",
        f"--defsym=APP_ResetTempMemHeap__Fv=0x{TEMP_HEAP_RESET:X}",
        f"--defsym=sceOpen=0x{SCE_OPEN:X}",
        f"--defsym=sceLseek=0x{SCE_LSEEK:X}",
        f"--defsym=func_8000A338=0x{RESOURCE_CACHE_READ:X}",
        f"--defsym=func_8000A28C=0x{FASTLOAD_CACHE_READ:X}",
        f"--defsym=APP_Malloc__FUiUiUi=0x{APP_MALLOC:X}",
        f"--defsym=APP_TempMalloc__FUiUi=0x{APP_TEMP_MALLOC:X}",
        f"--defsym=PSR_SetProjectionMatrices=0x{PROJECTION_HELPER:X}",
        str(out / "player_candidates.o"), str(out / "environment_candidates.o"),
        str(out / "environment_batch08_candidates.o"), str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def install_service(machine, address, result, calls, name):
    # `li r3, imm; blr` gives a deterministic SDK result for each test case.
    stub = (0x38600000 | (result & 0xFFFF)).to_bytes(4, "big") + bytes.fromhex("4e800020")
    machine.cpu.mem_write(address, stub)
    machine.cpu.ctl_flush_tb()

    def on_call(cpu, pc, size, user_data):
        if pc == address:
            args = [cpu.reg_read(UC_PPC_REG_3)]
            if name == "sceRead":
                args.extend((cpu.reg_read(UC_PPC_REG_4), cpu.reg_read(UC_PPC_REG_5)))
            calls.append(args)

    machine.cpu.hook_add(UC_HOOK_CODE, on_call)


def main():
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    source = ROOT / "research/engine_io_candidates.cpp"
    linker_script = ROOT / "research/player.ld"
    dol_path = ROOT / "baserom.dol"
    elf = compile_candidate()
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    results = {name: [] for name in FUNCTIONS}
    parser_calls = [[], []]
    for index, machine in enumerate((original, candidate)):
        for address in PARSER_HELPERS:
            machine.cpu.mem_write(address, bytes.fromhex("4e800020"))

        def on_parser(cpu, pc, size, user_data, output=parser_calls[index]):
            if pc in PARSER_HELPERS:
                output.append((PARSER_HELPERS[pc], cpu.reg_read(UC_PPC_REG_3),
                               cpu.reg_read(UC_PPC_REG_4)))

        machine.cpu.hook_add(UC_HOOK_CODE, on_parser)

    path_trace = {"conversion": [[], []], "load": [[], []]}
    load_helpers = (0x8000C574, candidate.symbols["func_8000C574"])
    for index, machine in enumerate((original, candidate)):
        machine.cpu.mem_write(PATH_CONVERTER, bytes.fromhex("4e800020"))

        def read_c_string(cpu, pointer):
            data = bytearray()
            while len(data) < 0x100:
                value = cpu.mem_read(pointer + len(data), 1)[0]
                if value == 0:
                    return data.decode("ascii")
                data.append(value)
            raise AssertionError("unterminated path passed to the path loader")

        def on_path_helper(cpu, pc, size, user_data, slot=index):
            if pc == PATH_CONVERTER:
                input_pointer = cpu.reg_read(UC_PPC_REG_3)
                output_pointer = cpu.reg_read(UC_PPC_REG_4)
                path_trace["conversion"][slot].append((read_c_string(cpu, input_pointer), output_pointer))
                cpu.mem_write(output_pointer, CONVERTED_PATH)
            if pc == load_helpers[slot]:
                path_pointer = cpu.reg_read(UC_PPC_REG_3)
                destination = cpu.reg_read(UC_PPC_REG_4)
                path_trace["load"][slot].append((read_c_string(cpu, path_pointer), destination))

        machine.cpu.hook_add(UC_HOOK_CODE, on_path_helper)

    # Isolate the wrapper from the renderer while observing the exact call ABI.
    projection_calls = [[], []]
    for index, machine in enumerate((original, candidate)):
        machine.cpu.mem_write(PROJECTION_HELPER, bytes.fromhex("4e800020"))

        def on_projection(cpu, pc, size, user_data, slot=index):
            if pc == PROJECTION_HELPER:
                projection_calls[slot].append((
                    cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                    cpu.reg_read(UC_PPC_REG_FPR1), cpu.reg_read(UC_PPC_REG_FPR2),
                    cpu.reg_read(UC_PPC_REG_FPR3)))

        machine.cpu.hook_add(UC_HOOK_CODE, on_projection)

    record_reader_calls = [[], []]
    for index, machine in enumerate((original, candidate)):
        machine.cpu.mem_write(GDS_RECORD_READER, bytes.fromhex("4e800020"))

        def on_record_reader(cpu, pc, size, user_data, slot=index):
            if pc == GDS_RECORD_READER:
                record_reader_calls[slot].append((cpu.reg_read(UC_PPC_REG_3),
                                                  cpu.reg_read(UC_PPC_REG_4),
                                                  cpu.reg_read(UC_PPC_REG_5)))

        machine.cpu.hook_add(UC_HOOK_CODE, on_record_reader)

    size_lookup_calls = [[], []]
    cache_calls = [[], []]
    fastload_cache_calls = [[], []]
    allocation_calls = {"APP_Malloc": [[], []], "APP_TempMalloc": [[], []]}
    lookup_result = [0, 0]
    cache_read_result = [0, 0]
    fastload_cache_result = [0, 0]
    cache_test_active = [False, False]
    fastload_test_active = [False, False]
    size_test_active = [False, False]
    service_result = {"sceOpen": [-1, -1], "sceLseek": [0, 0], "sceClose": [0, 0],
                      "sceRead": [0, 0]}
    file_service_calls = {name: [[], []] for name in ("sceOpen", "sceLseek", "sceClose", "sceRead")}
    file_service_addresses = {"sceOpen": SCE_OPEN, "sceLseek": SCE_LSEEK,
                              "sceClose": SCE_CLOSE, "sceRead": SCE_READ}
    allocation_addresses = {"APP_Malloc": APP_MALLOC, "APP_TempMalloc": APP_TEMP_MALLOC}
    for index, machine in enumerate((original, candidate)):
        for helper in (*file_service_addresses.values(), RESOURCE_LOOKUP, RESOURCE_CACHE_READ,
                       FASTLOAD_CACHE_READ, *allocation_addresses.values()):
            machine.cpu.mem_write(helper, bytes.fromhex("4e800020"))

        def on_size_lookup(cpu, pc, size, user_data, slot=index):
            if pc == RESOURCE_LOOKUP and size_test_active[slot]:
                args = (cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4))
                size_lookup_calls[slot].append(args)
                cpu.reg_write(UC_PPC_REG_3, lookup_result[slot])

        def on_resource_cache(cpu, pc, size, user_data, slot=index):
            if pc == RESOURCE_CACHE_READ and cache_test_active[slot]:
                cache_calls[slot].append((cpu.reg_read(UC_PPC_REG_3),
                                          cpu.reg_read(UC_PPC_REG_4),
                                          cpu.reg_read(UC_PPC_REG_5)))
                cpu.reg_write(UC_PPC_REG_3, cache_read_result[slot])

        def on_fastload_cache(cpu, pc, size, user_data, slot=index):
            if pc == FASTLOAD_CACHE_READ and fastload_test_active[slot]:
                fastload_cache_calls[slot].append((cpu.reg_read(UC_PPC_REG_3),
                                                   cpu.reg_read(UC_PPC_REG_4),
                                                   cpu.reg_read(UC_PPC_REG_5)))
                cpu.reg_write(UC_PPC_REG_3, fastload_cache_result[slot])

        def on_allocation(cpu, pc, size, user_data, slot=index):
            if not fastload_test_active[slot]:
                return
            for name, address in allocation_addresses.items():
                if pc == address:
                    args = [cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)]
                    if name == "APP_Malloc":
                        args.append(cpu.reg_read(UC_PPC_REG_5))
                    allocation_calls[name][slot].append(args)
                    cpu.reg_write(UC_PPC_REG_3, ALLOC_RESULT)

        def on_file_service(cpu, pc, size, user_data, slot=index):
            if not (size_test_active[slot] or cache_test_active[slot] or fastload_test_active[slot]):
                return
            for name, address in file_service_addresses.items():
                if pc == address:
                    args = [cpu.reg_read(UC_PPC_REG_3)]
                    if name == "sceOpen":
                        args.append(cpu.reg_read(UC_PPC_REG_4))
                    elif name == "sceLseek":
                        args.extend((cpu.reg_read(UC_PPC_REG_4),
                                     cpu.reg_read(UC_PPC_REG_5)))
                    elif name == "sceRead":
                        args.extend((cpu.reg_read(UC_PPC_REG_4),
                                     cpu.reg_read(UC_PPC_REG_5)))
                    file_service_calls[name][slot].append(args)
                    value = service_result[name][slot]
                    if name == "sceLseek" and isinstance(value, dict):
                        value = value.get(args[2], 0)
                    cpu.reg_write(UC_PPC_REG_3, value)

        machine.cpu.hook_add(UC_HOOK_CODE, on_size_lookup)
        machine.cpu.hook_add(UC_HOOK_CODE, on_resource_cache)
        machine.cpu.hook_add(UC_HOOK_CODE, on_fastload_cache)
        machine.cpu.hook_add(UC_HOOK_CODE, on_allocation)
        machine.cpu.hook_add(UC_HOOK_CODE, on_file_service)

    fast_load_calls = [[], []]
    heap_reset_calls = [[], []]
    fast_load_addresses = (FAST_LOAD, candidate.symbols["APP_FastLoadFromCD__FPcb"])
    for index, machine in enumerate((original, candidate)):
        machine.cpu.mem_write(TEMP_HEAP_RESET, bytes.fromhex("4e800020"))

        def on_heap_reset(cpu, pc, size, user_data, slot=index):
            if pc == TEMP_HEAP_RESET:
                heap_reset_calls[slot].append(True)

        def read_string(cpu, pointer):
            data = bytearray()
            while len(data) < 0x100:
                byte = cpu.mem_read(pointer + len(data), 1)[0]
                if byte == 0:
                    return data.decode("ascii")
                data.append(byte)
            raise AssertionError("unterminated test path")

        def on_fast_load(cpu, pc, size, user_data, slot=index):
            if pc == fast_load_addresses[slot]:
                fast_load_calls[slot].append((read_string(cpu, cpu.reg_read(UC_PPC_REG_3)),
                                              cpu.reg_read(UC_PPC_REG_4)))

        machine.cpu.hook_add(UC_HOOK_CODE, on_heap_reset)
        machine.cpu.hook_add(UC_HOOK_CODE, on_fast_load)

    for bytes_read in (37, 36, 0xFFFFFFFF):
        original_calls, candidate_calls = [], []
        install_service(original, SCE_READ, bytes_read, original_calls, "sceRead")
        install_service(candidate, SCE_READ, bytes_read, candidate_calls, "sceRead")
        args = (7, DESTINATION, 99, 37)
        original_return = original.call("func_8000C648", *args)
        candidate_return = candidate.call("func_8000C648", *args)
        expected = 1 if bytes_read == args[3] else 0
        expected_call = [[args[0], args[1], args[3]]]
        assert original_return == candidate_return == expected, (bytes_read, original_return, candidate_return, expected)
        assert original_calls == candidate_calls == expected_call, (bytes_read, original_calls, candidate_calls, expected_call)
        results["func_8000C648"].append({"sceRead_result": bytes_read,
                                         "expected_return": expected,
                                         "call_arguments": expected_call[0]})

    for close_result in (0, 1, 0xFFFFFFFF):
        original_calls, candidate_calls = [], []
        install_service(original, SCE_CLOSE, close_result, original_calls, "sceClose")
        install_service(candidate, SCE_CLOSE, close_result, candidate_calls, "sceClose")
        args = (13,)
        original_return = original.call("func_8000C684", *args)
        candidate_return = candidate.call("func_8000C684", *args)
        assert original_return == candidate_return == close_result
        assert original_calls == candidate_calls == [[args[0]]]
        results["func_8000C684"].append({"sceClose_result": close_result,
                                         "expected_return": close_result,
                                         "call_arguments": [args[0]]})

    payload = bytes((i * 29 + 7) & 0xFF for i in range(64))
    for byte_count in (0, 1, 7, 16, 31):
        for machine in (original, candidate):
            machine.cpu.mem_write(MEMORY_CURSOR, SOURCE_BYTES.to_bytes(4, "big"))
            machine.cpu.mem_write(SOURCE_BYTES, payload)
            machine.cpu.mem_write(COPY_DESTINATION, bytes([0xA5]) * 64)
        original.call("APP_GetBytesFromMemory__FPvi", COPY_DESTINATION, byte_count)
        candidate.call("APP_GetBytesFromMemory__FPvi", COPY_DESTINATION, byte_count)
        copied_left = bytes(original.cpu.mem_read(COPY_DESTINATION, 64))
        copied_right = bytes(candidate.cpu.mem_read(COPY_DESTINATION, 64))
        cursor_left = int.from_bytes(original.cpu.mem_read(MEMORY_CURSOR, 4), "big")
        cursor_right = int.from_bytes(candidate.cpu.mem_read(MEMORY_CURSOR, 4), "big")
        expected = payload[:byte_count] + bytes([0xA5]) * (64 - byte_count)
        assert copied_left == copied_right == expected, (byte_count, copied_left, copied_right)
        assert cursor_left == cursor_right == SOURCE_BYTES + byte_count, (byte_count, cursor_left, cursor_right)
        results["APP_GetBytesFromMemory__FPvi"].append(
            {"byte_count": byte_count, "cursor_after": cursor_left,
             "copied_prefix": payload[:byte_count].hex()})

    callback_addresses = (0x8000C0D0,
                          candidate.symbols["APP_GetBytesFromMemory__FPvi"])
    for name, parser_name, parser_address in (
            ("APP_LoadGDSFromMemory__FP7PSR_GDSPv", "PSR_ReadGDS", 0x800B269C),
            ("APP_LoadBADFromMemory__FP7PSR_BADPv", "PSR_ReadBAD", 0x800AE250)):
        for memory in (0, RESOURCE_MEMORY):
            parser_calls[0].clear()
            parser_calls[1].clear()
            for machine in (original, candidate):
                machine.cpu.mem_write(RESOURCE_CURSOR, (0x81655000).to_bytes(4, "big"))
            original.call(name, RESOURCE_OBJECT, memory)
            candidate.call(name, RESOURCE_OBJECT, memory)
            if memory:
                expected_left = [(parser_name, RESOURCE_OBJECT, callback_addresses[0])]
                expected_right = [(parser_name, RESOURCE_OBJECT, callback_addresses[1])]
                assert parser_calls == [expected_left, expected_right], (name, memory, parser_calls)
                cursor_left = int.from_bytes(original.cpu.mem_read(RESOURCE_CURSOR, 4), "big")
                cursor_right = int.from_bytes(candidate.cpu.mem_read(RESOURCE_CURSOR, 4), "big")
                assert cursor_left == cursor_right == memory, (name, cursor_left, cursor_right)
            else:
                assert parser_calls == [[], []], (name, memory, parser_calls)
                cursor_left = int.from_bytes(original.cpu.mem_read(RESOURCE_CURSOR, 4), "big")
                cursor_right = int.from_bytes(candidate.cpu.mem_read(RESOURCE_CURSOR, 4), "big")
                assert cursor_left == cursor_right == 0x81655000, (name, cursor_left, cursor_right)
            results[name].append({"memory_pointer": memory,
                                  "parser_calls": parser_calls[1].copy(),
                                  "cursor_after": cursor_right})

    for load_result in (0, 0x1234, 0x4567):
        path_trace["conversion"] = [[], []]
        path_trace["load"] = [[], []]
        for machine, load_helper in zip((original, candidate), load_helpers):
            machine.cpu.mem_write(PATH_INPUT, b"assets\\characters\\tom.dat\x00")
            machine.cpu.mem_write(load_helper,
                                  (0x38600000 | load_result).to_bytes(4, "big") + bytes.fromhex("4e800020"))
            machine.cpu.ctl_flush_tb()
        original_return = original.call("func_8000C534", PATH_INPUT, PATH_DESTINATION)
        candidate_return = candidate.call("func_8000C534", PATH_INPUT, PATH_DESTINATION)
        assert original_return == candidate_return == load_result
        for slot in range(2):
            assert path_trace["conversion"][slot] and len(path_trace["conversion"][slot]) == 1
            assert path_trace["load"][slot] and len(path_trace["load"][slot]) == 1
            input_path, converted_buffer = path_trace["conversion"][slot][0]
            loaded_path, destination = path_trace["load"][slot][0]
            assert input_path == "assets\\characters\\tom.dat"
            assert converted_buffer != 0 and loaded_path == CONVERTED_PATH[:-1].decode("ascii")
            assert destination == PATH_DESTINATION
        results["func_8000C534"].append({"load_result": load_result,
                                         "input_path": "assets\\characters\\tom.dat",
                                         "converted_path": CONVERTED_PATH[:-1].decode("ascii"),
                                         "destination": PATH_DESTINATION})

    size_cases = ((0x1234, -1, 0, 0, 0x1234),
                  (0, -1, 0, 0, 0),
                  (0, 7, 4096, 99, 4096))
    for cached_size, open_result, file_size, close_result, expected_return in size_cases:
        path_trace["conversion"] = [[], []]
        for slot, machine in enumerate((original, candidate)):
            size_lookup_calls[slot].clear()
            for calls in file_service_calls.values():
                calls[slot].clear()
            lookup_result[slot] = cached_size
            service_result["sceOpen"][slot] = open_result & 0xFFFFFFFF
            service_result["sceLseek"][slot] = file_size
            service_result["sceClose"][slot] = close_result & 0xFFFFFFFF
            machine.cpu.mem_write(PATH_INPUT, b"assets\\records\\length.bin\x00")
            machine.cpu.mem_write(GAME_GLOBAL_PTR, GAME_GLOBAL_FIXTURE.to_bytes(4, "big"))
            manager_slot = GAME_GLOBAL_FIXTURE + 0x2D898
            machine.cpu.mem_write(manager_slot, RESOURCE_MANAGER_FIXTURE.to_bytes(4, "big"))
            machine.cpu.mem_write(RESOURCE_MANAGER_FIXTURE + 8,
                                  DISPATCH_FIXTURE.to_bytes(4, "big"))
            machine.cpu.mem_write(DISPATCH_FIXTURE + 0x20, (0x34).to_bytes(2, "big"))
            machine.cpu.mem_write(DISPATCH_FIXTURE + 0x24,
                                  RESOURCE_LOOKUP.to_bytes(4, "big"))
            machine.cpu.ctl_flush_tb()
            size_test_active[slot] = True
        left = original.call("func_8000C498", PATH_INPUT)
        right = candidate.call("func_8000C498", PATH_INPUT)
        for slot, result in enumerate((left, right)):
            size_test_active[slot] = False
            assert result == expected_return
            assert len(size_lookup_calls[slot]) == 1
            assert size_lookup_calls[slot][0][0] == RESOURCE_MANAGER_FIXTURE + 0x34
            assert path_trace["conversion"][slot] == [(
                "assets\\records\\length.bin", size_lookup_calls[slot][0][1])]
            assert file_service_calls["sceOpen"][slot] == (
                [[size_lookup_calls[slot][0][1], 1]] if not cached_size else [])
            if not cached_size and open_result >= 0:
                assert file_service_calls["sceLseek"][slot] == [[open_result, 0, 2]]
                assert file_service_calls["sceClose"][slot] == [[open_result]]
            else:
                assert file_service_calls["sceLseek"][slot] == []
                assert file_service_calls["sceClose"][slot] == []
        results["func_8000C498"].append({"cached_size": cached_size,
                                         "open_result": open_result,
                                         "fallback_file_size": file_size,
                                         "expected_return": expected_return})

    # func_8000C534 tests stubbed func_8000C574; restore both real bodies before
    # exercising the implementation itself below.
    original.cpu.mem_write(0x8000C574, dol.read(0x8000C574, 172))
    candidate_address, candidate_body = elf_function_bytes(
        elf, "func_8000C574")
    candidate.cpu.mem_write(candidate_address, candidate_body)
    for machine in (original, candidate):
        machine.cpu.ctl_flush_tb()

    cache_cases = ((55, -1, 0, 0, 55),
                   (0, -1, 0, 0, 0),
                   (0, 7, 64, 37, 37))
    for cached_read, open_result, file_size, read_result, expected_return in cache_cases:
        for slot, machine in enumerate((original, candidate)):
            cache_calls[slot].clear()
            for calls in file_service_calls.values():
                calls[slot].clear()
            cache_read_result[slot] = cached_read
            service_result["sceOpen"][slot] = open_result & 0xFFFFFFFF
            service_result["sceLseek"][slot] = {2: file_size, 0: 0}
            service_result["sceRead"][slot] = read_result
            service_result["sceClose"][slot] = 0xFFFFFFFF
            machine.cpu.mem_write(PATH_INPUT, b"assets\\records\\cache.bin\x00")
            machine.cpu.mem_write(GAME_GLOBAL_PTR, GAME_GLOBAL_FIXTURE.to_bytes(4, "big"))
            manager_slot = GAME_GLOBAL_FIXTURE + 0x2D898
            machine.cpu.mem_write(manager_slot, RESOURCE_MANAGER_FIXTURE.to_bytes(4, "big"))
            for address in file_service_addresses.values():
                machine.cpu.mem_write(address, bytes.fromhex("4e800020"))
            cache_test_active[slot] = True
        left = original.call("func_8000C574", PATH_INPUT, PATH_DESTINATION)
        right = candidate.call("func_8000C574", PATH_INPUT, PATH_DESTINATION)
        for slot, result in enumerate((left, right)):
            cache_test_active[slot] = False
            assert result == expected_return, (cached_read, open_result, file_size,
                                                read_result, expected_return, left, right,
                                                {k: v[slot] for k, v in file_service_calls.items()},
                                                cache_calls[slot])
            assert cache_calls[slot] == [(RESOURCE_MANAGER_FIXTURE, PATH_INPUT, PATH_DESTINATION)]
            assert file_service_calls["sceOpen"][slot] == (
                [[PATH_INPUT, 1]] if not cached_read else [])
            if not cached_read and open_result >= 0:
                assert file_service_calls["sceLseek"][slot] == [
                    [open_result, 0, 2], [open_result, 0, 0]]
                assert file_service_calls["sceRead"][slot] == [[
                    open_result, PATH_DESTINATION, file_size]]
                assert file_service_calls["sceClose"][slot] == [[open_result]]
            else:
                for name in ("sceLseek", "sceRead", "sceClose"):
                    assert file_service_calls[name][slot] == []
        results["func_8000C574"].append({"cached_read": cached_read,
                                         "open_result": open_result,
                                         "file_size": file_size,
                                         "sceRead_result": read_result,
                                         "expected_return": expected_return})

    for enabled in (0, 1, 2, 0xFFFFFFFF):
        projection_calls[0].clear()
        projection_calls[1].clear()
        original.call("APP_WidescreenMode__Fb", enabled)
        candidate.call("APP_WidescreenMode__Fb", enabled)
        assert len(projection_calls[0]) == len(projection_calls[1]) == 1
        original_args, candidate_args = projection_calls[0][0], projection_calls[1][0]
        assert original_args == candidate_args, (enabled, original_args, candidate_args)
        assert original_args[:2] == (0, enabled)
        expected_float_bits = (0x3F800000, 0x47800000, 0x44610000)
        actual_float_bits = tuple(
            struct.unpack(">I", struct.pack(">f", struct.unpack(">d", value.to_bytes(8, "big"))[0]))[0]
            for value in original_args[2:])
        assert actual_float_bits == expected_float_bits, (enabled, actual_float_bits)
        results["APP_WidescreenMode__Fb"].append({"enabled": enabled,
                                                 "projection_arguments": [
                                                     original_args[0], original_args[1],
                                                     *[f"0x{x:08X}" for x in actual_float_bits]]})

    for memory in (0, 0x81658000):
        record_reader_calls[0].clear()
        record_reader_calls[1].clear()
        for machine in (original, candidate):
            machine.cpu.mem_write(RESOURCE_CURSOR, (0x81659000).to_bytes(4, "big"))
            machine.cpu.mem_write(RESOURCE_OBJECT, bytes([0xA5]) * 0x40)
        original.call("func_8000C14C", RESOURCE_OBJECT, memory)
        candidate.call("func_8000C14C", RESOURCE_OBJECT, memory)
        left_object = bytes(original.cpu.mem_read(RESOURCE_OBJECT, 0x40))
        right_object = bytes(candidate.cpu.mem_read(RESOURCE_OBJECT, 0x40))
        left_cursor = int.from_bytes(original.cpu.mem_read(RESOURCE_CURSOR, 4), "big")
        right_cursor = int.from_bytes(candidate.cpu.mem_read(RESOURCE_CURSOR, 4), "big")
        if memory == 0:
            assert left_object == right_object == bytes([0xA5]) * 0x40
            assert left_cursor == right_cursor == 0x81659000
            assert record_reader_calls == [[], []]
        else:
            assert left_object == right_object == bytes(0x30) + bytes([0xA5]) * 0x10
            assert left_cursor == right_cursor == memory
            assert len(record_reader_calls[0]) == len(record_reader_calls[1]) == 1
            args_left, args_right = record_reader_calls[0][0], record_reader_calls[1][0]
            assert args_left[0] == args_right[0] == RESOURCE_OBJECT
            assert args_left[1] == 0x8000C0D0
            assert args_right[1] == candidate.symbols["APP_GetBytesFromMemory__FPvi"]
            assert args_left[2] == args_right[2] == 1
        results["func_8000C14C"].append({"memory_pointer": memory,
                                         "cursor_after": left_cursor,
                                         "record_reader_calls": len(record_reader_calls[0])})

    for function, parser_name, structure_size in (
            ("APP_LoadBAD__FP7PSR_BADPc", "PSR_ReadBAD", 0x14),
            ("APP_LoadGDS__FP7PSR_GDSPc", "PSR_ReadGDS", 0x30)):
        parser_address = next(address for address, name in PARSER_HELPERS.items()
                              if name == parser_name)
        for memory in (0, 0x81658000):
            parser_calls[0].clear()
            parser_calls[1].clear()
            fast_load_calls[0].clear()
            fast_load_calls[1].clear()
            heap_reset_calls[0].clear()
            heap_reset_calls[1].clear()
            for slot, machine in enumerate((original, candidate)):
                machine.cpu.mem_write(PATH_INPUT, b"assets\\records\\test.bin\x00")
                helper = fast_load_addresses[slot]
                if memory == 0:
                    fast_load_stub = bytes.fromhex("38600000 4e800020")
                else:
                    fast_load_stub = bytes.fromhex("3c608165 60638000 4e800020")
                machine.cpu.mem_write(helper, fast_load_stub)
                machine.cpu.mem_write(TEMP_HEAP_RESET, bytes.fromhex("4e800020"))
                machine.cpu.mem_write(parser_address, bytes.fromhex("4e800020"))
                machine.cpu.mem_write(RESOURCE_OBJECT, bytes([0xA5]) * 0x40)
                machine.cpu.ctl_flush_tb()
            result_left = original.call(function, RESOURCE_OBJECT, PATH_INPUT)
            result_right = candidate.call(function, RESOURCE_OBJECT, PATH_INPUT)
            assert result_left == result_right == 1
            assert fast_load_calls == [[("assets\\records\\test.bin", 1)],
                                       [("assets\\records\\test.bin", 1)]]
            assert heap_reset_calls == [[True], [True]]
            expected_parser_calls = 1 if memory else 0
            assert len(parser_calls[0]) == len(parser_calls[1]) == expected_parser_calls
            expected_callback = (0x8000C0D0, candidate.symbols["APP_GetBytesFromMemory__FPvi"])
            if memory:
                for slot, call in enumerate(parser_calls):
                    assert call[0][0] == parser_name
                    assert call[0][1] == RESOURCE_OBJECT
                    assert call[0][2] == expected_callback[slot]
            left_object = bytes(original.cpu.mem_read(RESOURCE_OBJECT, 0x40))
            right_object = bytes(candidate.cpu.mem_read(RESOURCE_OBJECT, 0x40))
            expected_object = bytes(structure_size) + bytes([0xA5]) * (0x40 - structure_size)
            assert left_object == right_object == expected_object
            results[function].append({"memory_result": memory, "return": result_left,
                                      "path": "assets\\records\\test.bin",
                                      "parser_calls": expected_parser_calls,
                                      "heap_reset_calls": len(heap_reset_calls[0]),
                                      "structure_bytes_cleared": structure_size})

    # The disk-loader wrappers stubbed APP_FastLoadFromCD; restore its exact
    # original and candidate bodies before exercising the next larger routine.
    original.cpu.mem_write(FAST_LOAD, dol.read(FAST_LOAD, 212))
    candidate_fastload_address, candidate_fastload_body = elf_function_bytes(
        elf, "APP_FastLoadFromCD__FPcb")
    candidate.cpu.mem_write(candidate_fastload_address, candidate_fastload_body)
    for machine in (original, candidate):
        machine.cpu.ctl_flush_tb()

    fastload_cases = ((ALLOC_RESULT, -1, 0, 0, 1, ALLOC_RESULT),
                      (0, -1, 0, 0, 0, 0),
                      (0, 7, 64, 37, 0, ALLOC_RESULT),
                      (0, 7, 64, 37, 1, ALLOC_RESULT))
    for cache_hit, open_result, file_size, read_result, temporary_heap, expected_return in fastload_cases:
        path_trace["conversion"] = [[], []]
        for slot, machine in enumerate((original, candidate)):
            fast_load_calls[slot].clear()
            fastload_cache_calls[slot].clear()
            allocation_calls["APP_Malloc"][slot].clear()
            allocation_calls["APP_TempMalloc"][slot].clear()
            for calls in file_service_calls.values():
                calls[slot].clear()
            fastload_cache_result[slot] = cache_hit
            service_result["sceOpen"][slot] = open_result & 0xFFFFFFFF
            service_result["sceLseek"][slot] = {2: file_size, 0: 0}
            service_result["sceRead"][slot] = read_result
            service_result["sceClose"][slot] = 0xFFFFFFFF
            machine.cpu.mem_write(PATH_INPUT, b"assets\\movies\\intro.dat\x00")
            machine.cpu.mem_write(GAME_GLOBAL_PTR, GAME_GLOBAL_FIXTURE.to_bytes(4, "big"))
            manager_slot = GAME_GLOBAL_FIXTURE + 0x2D898
            machine.cpu.mem_write(manager_slot, RESOURCE_MANAGER_FIXTURE.to_bytes(4, "big"))
            for address in file_service_addresses.values():
                machine.cpu.mem_write(address, bytes.fromhex("4e800020"))
            machine.cpu.mem_write(FASTLOAD_CACHE_READ, bytes.fromhex("4e800020"))
            for address in allocation_addresses.values():
                machine.cpu.mem_write(address, bytes.fromhex("4e800020"))
            fastload_test_active[slot] = True
            machine.cpu.ctl_flush_tb()
        left = original.call("APP_FastLoadFromCD__FPcb", PATH_INPUT, temporary_heap)
        right = candidate.call("APP_FastLoadFromCD__FPcb", PATH_INPUT, temporary_heap)
        for slot, result in enumerate((left, right)):
            fastload_test_active[slot] = False
            assert result == expected_return, (cache_hit, open_result, file_size,
                                                read_result, temporary_heap, left, right)
            assert fast_load_calls[slot] == [("assets\\movies\\intro.dat", temporary_heap)]
            assert len(fastload_cache_calls[slot]) == 1
            cache_args = fastload_cache_calls[slot][0]
            assert cache_args[0] == RESOURCE_MANAGER_FIXTURE
            assert cache_args[2] == temporary_heap
            assert path_trace["conversion"][slot] == [(
                "assets\\movies\\intro.dat", cache_args[1])]
            assert file_service_calls["sceOpen"][slot] == (
                [[cache_args[1], 1]] if not cache_hit else [])
            allocator = "APP_TempMalloc" if temporary_heap else "APP_Malloc"
            other_allocator = "APP_Malloc" if temporary_heap else "APP_TempMalloc"
            if not cache_hit and open_result >= 0:
                assert allocation_calls[allocator][slot] == (
                    [[file_size, 0x40]] if temporary_heap else [[file_size, 0x40, 2]]), (
                        allocator, slot, allocation_calls)
                assert allocation_calls[other_allocator][slot] == []
                assert file_service_calls["sceLseek"][slot] == [
                    [open_result, 0, 2], [open_result, 0, 0]]
                assert file_service_calls["sceRead"][slot] == [[
                    open_result, ALLOC_RESULT, file_size]]
                assert file_service_calls["sceClose"][slot] == [[open_result]]
            else:
                assert allocation_calls["APP_Malloc"][slot] == []
                assert allocation_calls["APP_TempMalloc"][slot] == []
                for name in ("sceLseek", "sceRead", "sceClose"):
                    assert file_service_calls[name][slot] == []
        results["APP_FastLoadFromCD__FPcb"].append({
            "cache_hit": cache_hit, "open_result": open_result,
            "file_size": file_size, "sceRead_result": read_result,
            "temporary_heap": temporary_heap, "return": expected_return})

    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1(dol_path.read_bytes()).hexdigest(),
        "source_sha256": {"baserom.dol": sha256(dol_path),
                           "tools/verify_resource_io_wrappers.py": sha256(Path(__file__)),
                           "research/engine_io_candidates.cpp": sha256(source),
                           "research/player_candidates.cpp": sha256(ROOT / "research/player_candidates.cpp"),
                           "research/environment_candidates.cpp": sha256(ROOT / "research/environment_candidates.cpp"),
                           "research/environment_batch08_candidates.cpp": sha256(ROOT / "research/environment_batch08_candidates.cpp"),
                           "research/player.ld": sha256(linker_script),
                           "build/research/resource_io_verification.ld": sha256(ROOT / "build/research/resource_io_verification.ld")},
        "elf_path": "build/research/resource_io_test_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": {name: len(cases) for name, cases in results.items()},
        "per_function_addresses": {name: FUNCTIONS[name][0] for name in results},
        "results": results,
        "scope": "resource read/close return values and arguments, memory-reader copy bounds and cursor advancement for five lengths, BAD/GDS memory-loader null and callback-forwarding paths, disk-backed BAD/GDS loader buffer clearing, path/heap/parser forwarding and return behavior, GDS record-reader clearing/cursor/callback behavior for func_8000C14C, resource-size cache/disc fallback paths for func_8000C498, full-file cache/disc read and seek paths for func_8000C574, APP_FastLoadFromCD cache/open/allocation/read/close paths for both heap modes, three converted-path load/return cases for func_8000C534, and four exact projection-call ABI cases for APP_WidescreenMode__Fb",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
