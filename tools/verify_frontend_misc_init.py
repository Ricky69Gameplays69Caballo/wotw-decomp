"""Verify the readable func_800CFD24 frontend initialization routine."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_CR,
                               UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPR0,
                               UC_PPC_REG_FPR1)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ENTRY, SYMBOL = 0x800CFD24, "func_800CFD24"
RESET_ENTRY, RESET_SYMBOL = 0x800BCF60, "func_800BCF60"
PENDING_ENTRY, PENDING_SYMBOL = 0x800BFCC8, "func_800BFCC8"
PENDING_HELPER = 0x800C15E8
RNG_ENTRY, RNG_SYMBOL = 0x800BFD04, "func_800BFD04"
TWIST_ENTRY, TWIST_SYMBOL = 0x800BFD44, "func_800BFD44"
NEXT_ENTRY, NEXT_SYMBOL = 0x800BFEB8, "func_800BFEB8"
PRIMARY_ENTRY, PRIMARY_SYMBOL = 0x800BFF34, "func_800BFF34"
SECONDARY_ENTRY, SECONDARY_SYMBOL = 0x800BFF70, "func_800BFF70"
MODE_ENTRY, MODE_SYMBOL = 0x800BFFC4, "func_800BFFC4"
RESOURCE_ENTRY, RESOURCE_SYMBOL = 0x800C00A0, "func_800C00A0"
NOTIFY_ENTRY, NOTIFY_SYMBOL = 0x800C015C, "func_800C015C"
INIT_OBJECT_ENTRY, INIT_OBJECT_SYMBOL = 0x800C00FC, "func_800C00FC"
VECTOR_ORIENT_ENTRY, VECTOR_ORIENT_SYMBOL = 0x800C01D0, "func_800C01D0"
SHUTDOWN_ENTRY, SHUTDOWN_SYMBOL = 0x800C036C, "func_800C036C"
SHUTDOWN_SERVICES = (0x800C5504, 0x800C2310, 0x800C6974, 0x800C2FB8, 0x800C1D04)
SHUTDOWN_SEQUENCE_ENTRY, SHUTDOWN_SEQUENCE_SYMBOL = 0x800C0300, "func_800C0300"
SHUTDOWN_SEQUENCE_SERVICES = (0x800C0C90, 0x800C015C, 0x800C10AC,
                              0x800CFD58, 0x800CDC58, 0x800CA08C)
CORE_INIT_ENTRY, CORE_INIT_SYMBOL = 0x800C023C, "func_800C023C"
CORE_INIT_SERVICES = (0x800C0DAC, 0x800C0C48, 0x800C0518, 0x800C233C,
                      0x800C4928, 0x800C00FC, 0x800C60C0, 0x800C0F9C)
NORMALIZE_ENTRY, NORMALIZE_SYMBOL = 0x800C0EE4, "func_800C0EE4"
FLOAT_CONVERT_ENTRY, FLOAT_CONVERT_SYMBOL = 0x800C0E60, "func_800C0E60"
STATE_RESET_ENTRY, STATE_RESET_SYMBOL = 0x800C0C48, "func_800C0C48"
RESOURCE_COMPARE_ENTRY, RESOURCE_COMPARE_SYMBOL = 0x800C0BF0, "func_800C0BF0"
RESOURCE_COMPARE_LOGGER = 0x8008254C
OBJECT_CLEANUP_ENTRY, OBJECT_CLEANUP_SYMBOL = 0x800C0C90, "func_800C0C90"
OBJECT_CLEANUP_SERVICES = (0x800C44A8, 0x800C51CC, 0x800C0460)
LOG10_ENTRY, LOG10_SYMBOL = 0x800C78F8, "func_800C78F8"
NATURAL_LOG_ENTRY, NATURAL_LOG_SYMBOL = 0x800C7A24, "func_800C7A24"
STREAM_INIT_ENTRY, STREAM_INIT_SYMBOL = 0x800C7DC4, "func_800C7DC4"
STREAM_BUNDLE_ENTRY, STREAM_BUNDLE_SYMBOL = 0x800C7E20, "func_800C7E20"
STREAM_READ_ENTRY, STREAM_READ_SYMBOL = 0x800C7CD0, "func_800C7CD0"
STREAM_READ_CALLBACK, STREAM_READ_REPORTER = 0x800D0F00, 0x800C82DC
LIST_CALLBACK = 0x800D0F10
CALLBACK_DISPATCH_ENTRY, CALLBACK_DISPATCH_SYMBOL = 0x800C82DC, "func_800C82DC"
FILE_READ_ENTRY, FILE_READ_SYMBOL = 0x800C733C, "func_800C733C"
FILE_READ_HELPER, FILE_COPY_HELPER = 0x800930A0, 0x800827D0
FILE_IO_GLOBAL = 0x80189DF0
FILE_COMPLETE_CALLBACK = 0x800C7274
FILE_CALLBACK_A, FILE_CALLBACK_B = 0x800D0F20, 0x800D0F30
FILE_TRANSFER_ENTRY, FILE_TRANSFER_SYMBOL = 0x800C7298, "func_800C7298"
LOGGER = 0x800C03A8
RESOURCE_VALIDITY = 0x800CD99C
RESOURCE_REGISTER = 0x800CAA38
RESOURCE_CALLBACK = 0x800CDA54
CONFIGURE_MODE = 0x800CB160
SELECT_MODE = 0x800CDC5C
RNG_STATE = 0x80258930
RNG_INDEX = 0x80259714
RNG_CURSOR = 0x80259F44
SDA_BASE = 0x802613A0
OUTPUT = SDA_BASE - 0x74F8
FIRST = SDA_BASE - 0x6610
SECOND = SDA_BASE - 0x660C
HELPERS = (0x800D076C, 0x800D0764)
FUNCTIONS = {SYMBOL: (ENTRY, None), RESET_SYMBOL: (RESET_ENTRY, None),
             PENDING_SYMBOL: (PENDING_ENTRY, None), RNG_SYMBOL: (RNG_ENTRY, None)}
FUNCTIONS[TWIST_SYMBOL] = (TWIST_ENTRY, None)
FUNCTIONS[NEXT_SYMBOL] = (NEXT_ENTRY, None)
FUNCTIONS[PRIMARY_SYMBOL] = (PRIMARY_ENTRY, None)
FUNCTIONS[SECONDARY_SYMBOL] = (SECONDARY_ENTRY, None)
FUNCTIONS[MODE_SYMBOL] = (MODE_ENTRY, None)
FUNCTIONS[RESOURCE_SYMBOL] = (RESOURCE_ENTRY, None)
FUNCTIONS[NOTIFY_SYMBOL] = (NOTIFY_ENTRY, None)
FUNCTIONS[INIT_OBJECT_SYMBOL] = (INIT_OBJECT_ENTRY, None)
FUNCTIONS[VECTOR_ORIENT_SYMBOL] = (VECTOR_ORIENT_ENTRY, None)
FUNCTIONS[SHUTDOWN_SYMBOL] = (SHUTDOWN_ENTRY, None)
FUNCTIONS[SHUTDOWN_SEQUENCE_SYMBOL] = (SHUTDOWN_SEQUENCE_ENTRY, None)
FUNCTIONS[CORE_INIT_SYMBOL] = (CORE_INIT_ENTRY, None)
FUNCTIONS[NORMALIZE_SYMBOL] = (NORMALIZE_ENTRY, None)
FUNCTIONS[FLOAT_CONVERT_SYMBOL] = (FLOAT_CONVERT_ENTRY, None)
FUNCTIONS[STATE_RESET_SYMBOL] = (STATE_RESET_ENTRY, None)
FUNCTIONS[RESOURCE_COMPARE_SYMBOL] = (RESOURCE_COMPARE_ENTRY, None)
FUNCTIONS[OBJECT_CLEANUP_SYMBOL] = (OBJECT_CLEANUP_ENTRY, None)
FUNCTIONS[LOG10_SYMBOL] = (LOG10_ENTRY, None)
FUNCTIONS[NATURAL_LOG_SYMBOL] = (NATURAL_LOG_ENTRY, None)
FUNCTIONS[STREAM_INIT_SYMBOL] = (STREAM_INIT_ENTRY, None)
FUNCTIONS[STREAM_BUNDLE_SYMBOL] = (STREAM_BUNDLE_ENTRY, None)
FUNCTIONS[STREAM_READ_SYMBOL] = (STREAM_READ_ENTRY, None)
FUNCTIONS[CALLBACK_DISPATCH_SYMBOL] = (CALLBACK_DISPATCH_ENTRY, None)
FUNCTIONS[FILE_READ_SYMBOL] = (FILE_READ_ENTRY, None)
FUNCTIONS[FILE_TRANSFER_SYMBOL] = (FILE_TRANSFER_ENTRY, None)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run():
    report_path = ROOT / "build/research/frontend-misc-init-verification.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "frontend_misc_candidates")
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    machines = (original, candidate)
    calls = {m: [] for m in machines}
    for machine in machines:
        def intercept(cpu, address, size, data, target=machine):
            calls[target].append((address, cpu.reg_read(UC_PPC_REG_FPR1)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        for helper in HELPERS:
            machine.cpu.hook_add(UC_HOOK_CODE, intercept, begin=helper, end=helper)
    pending_calls = {machine: [] for machine in machines}
    for machine in machines:
        def intercept_pending(cpu, address, size, data, target=machine):
            pending_calls[target].append(address)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_pending,
                             begin=PENDING_HELPER, end=PENDING_HELPER)
    logger_calls = {machine: [] for machine in machines}
    logger_args = {machine: [] for machine in machines}
    mode_calls = {machine: [] for machine in machines}
    for machine in machines:
        def intercept_logger(cpu, address, size, data, target=machine):
            logger_calls[target].append(cpu.reg_read(UC_PPC_REG_3))
            logger_args[target].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_0 + 4)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_logger, begin=LOGGER, end=LOGGER)
        def intercept_mode_service(cpu, address, size, data, target=machine):
            mode_calls[target].append((address, cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        for service in (CONFIGURE_MODE, SELECT_MODE):
            machine.cpu.hook_add(UC_HOOK_CODE, intercept_mode_service,
                                 begin=service, end=service)
    resource_calls = {machine: [] for machine in machines}
    resource_results = {machine: 0 for machine in machines}
    for machine in machines:
        def intercept_validity(cpu, address, size, data, target=machine):
            resource_calls[target].append(("validity", cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_3, resource_results[target])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        def intercept_register(cpu, address, size, data, target=machine):
            resource_calls[target].append(("register", cpu.reg_read(UC_PPC_REG_3),
                                           cpu.reg_read(UC_PPC_REG_0 + 4)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_validity,
                             begin=RESOURCE_VALIDITY, end=RESOURCE_VALIDITY)
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_register,
                             begin=RESOURCE_REGISTER, end=RESOURCE_REGISTER)
    notify_calls = {machine: [] for machine in machines}
    for machine in machines:
        def intercept_notify(cpu, address, size, data, target=machine):
            notify_calls[target].append(cpu.reg_read(UC_PPC_REG_3))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_notify,
                             begin=0x800CDA08, end=0x800CDA08)
    shutdown_calls = {machine: [] for machine in machines}
    for machine in machines:
        def intercept_shutdown_service(cpu, address, size, data, target=machine):
            shutdown_calls[target].append(address)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        for service in SHUTDOWN_SERVICES:
            machine.cpu.hook_add(UC_HOOK_CODE, intercept_shutdown_service,
                                 begin=service, end=service)
    shutdown_sequence_calls = {machine: [] for machine in machines}
    shutdown_sequence_intercept_enabled = {machine: False for machine in machines}
    for machine in machines:
        def intercept_shutdown_sequence_service(cpu, address, size, data, target=machine):
            if not shutdown_sequence_intercept_enabled[target]:
                return
            shutdown_sequence_calls[target].append(address)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        for service in SHUTDOWN_SEQUENCE_SERVICES:
            machine.cpu.hook_add(UC_HOOK_CODE, intercept_shutdown_sequence_service,
                                 begin=service, end=service)
    core_init_calls = {machine: [] for machine in machines}
    core_init_intercept_enabled = {machine: False for machine in machines}
    for machine in machines:
        def intercept_core_init_service(cpu, address, size, data, target=machine):
            if not core_init_intercept_enabled[target]:
                return
            core_init_calls[target].append((address, cpu.reg_read(UC_PPC_REG_3),
                                             cpu.reg_read(UC_PPC_REG_0 + 4)))
            if address == CORE_INIT_SERVICES[0]:
                cpu.reg_write(UC_PPC_REG_3, 0xCAFEBABE)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        for service in CORE_INIT_SERVICES:
            machine.cpu.hook_add(UC_HOOK_CODE, intercept_core_init_service,
                                 begin=service, end=service)

    file_chunk_reads = {machine: [] for machine in machines}
    file_copy_calls = {machine: [] for machine in machines}
    file_transfer_start_status = {machine: 1 for machine in machines}
    file_transfer_sync_completion = {machine: True for machine in machines}
    file_transfer_callback_calls = {machine: [] for machine in machines}
    file_transfer_callback_trigger = {machine: 1 for machine in machines}
    file_transfer_fill_buffer = {machine: False for machine in machines}
    for machine in machines:
        def intercept_file_chunk_read(cpu, address, size, data, target=machine):
            file_info = cpu.reg_read(UC_PPC_REG_3)
            buffer = cpu.reg_read(UC_PPC_REG_0 + 4)
            read_size = cpu.reg_read(UC_PPC_REG_0 + 5)
            offset = cpu.reg_read(UC_PPC_REG_0 + 6)
            callback = cpu.reg_read(UC_PPC_REG_0 + 7)
            priority = cpu.reg_read(UC_PPC_REG_0 + 8)
            file_chunk_reads[target].append((file_info, buffer, read_size, offset, callback, priority))
            if file_transfer_fill_buffer[target]:
                cpu.mem_write(buffer, bytes(((offset + index) & 0xFF) for index in range(read_size)))
            cpu.reg_write(UC_PPC_REG_3, file_transfer_start_status[target])
            if file_transfer_sync_completion[target]:
                cpu.mem_write(FILE_IO_GLOBAL, struct.pack(">I", 1))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        def intercept_file_copy(cpu, address, size, data, target=machine):
            destination_addr = cpu.reg_read(UC_PPC_REG_3)
            source_addr = cpu.reg_read(UC_PPC_REG_0 + 4)
            length = cpu.reg_read(UC_PPC_REG_0 + 5)
            file_copy_calls[target].append((destination_addr, source_addr, length))
            cpu.mem_write(destination_addr, bytes(cpu.mem_read(source_addr, length)))
            cpu.reg_write(UC_PPC_REG_3, destination_addr)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        def intercept_file_transfer_callback(cpu, address, size, data, target=machine):
            file_transfer_callback_calls[target].append(address)
            if len(file_transfer_callback_calls[target]) >= file_transfer_callback_trigger[target]:
                cpu.mem_write(FILE_IO_GLOBAL, struct.pack(">I", 1))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_file_chunk_read,
                             begin=FILE_READ_HELPER, end=FILE_READ_HELPER)
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_file_copy,
                             begin=FILE_COPY_HELPER, end=FILE_COPY_HELPER)
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_file_transfer_callback,
                             begin=FILE_CALLBACK_A, end=FILE_CALLBACK_A)
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_file_transfer_callback,
                             begin=FILE_CALLBACK_B, end=FILE_CALLBACK_B)

    stream_read_calls = {machine: [] for machine in machines}
    stream_read_results = {machine: [] for machine in machines}
    stream_read_indices = {machine: 0 for machine in machines}
    stream_read_reports = {machine: [] for machine in machines}
    stream_read_report_intercept_enabled = {machine: True for machine in machines}
    dispatch_callback_calls = {machine: [] for machine in machines}
    dispatch_callback_results = {machine: [] for machine in machines}
    dispatch_callback_indices = {machine: 0 for machine in machines}
    for machine in machines:
        def intercept_stream_read(cpu, address, size, data, target=machine):
            stream_read_calls[target].append((cpu.reg_read(UC_PPC_REG_3),
                                              cpu.reg_read(UC_PPC_REG_0 + 4),
                                              cpu.reg_read(UC_PPC_REG_0 + 5)))
            index = stream_read_indices[target]
            values = stream_read_results[target]
            result = values[index] if index < len(values) else 0
            stream_read_indices[target] = index + 1
            cpu.reg_write(UC_PPC_REG_3, result)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        def intercept_stream_report(cpu, address, size, data, target=machine):
            if not stream_read_report_intercept_enabled[target]:
                return
            stream_read_reports[target].append((cpu.reg_read(UC_PPC_REG_3),
                                                 cpu.reg_read(UC_PPC_REG_0 + 4)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        def intercept_dispatch_callback(cpu, address, size, data, target=machine):
            dispatch_callback_calls[target].append(cpu.reg_read(UC_PPC_REG_3))
            index = dispatch_callback_indices[target]
            values = dispatch_callback_results[target]
            result = values[index] if index < len(values) else 0
            dispatch_callback_indices[target] = index + 1
            cpu.reg_write(UC_PPC_REG_3, result)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_stream_read,
                             begin=STREAM_READ_CALLBACK, end=STREAM_READ_CALLBACK)
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_stream_report,
                             begin=STREAM_READ_REPORTER, end=STREAM_READ_REPORTER)
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_dispatch_callback,
                             begin=LIST_CALLBACK, end=LIST_CALLBACK)

    object_cleanup_calls = {machine: [] for machine in machines}
    for machine in machines:
        def intercept_object_cleanup_service(cpu, address, size, data, target=machine):
            object_cleanup_calls[target].append((address, cpu.reg_read(UC_PPC_REG_3),
                                                   cpu.reg_read(UC_PPC_REG_0 + 4)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        for service in OBJECT_CLEANUP_SERVICES:
            machine.cpu.hook_add(UC_HOOK_CODE, intercept_object_cleanup_service,
                                 begin=service, end=service)

    resource_compare_logs = {machine: [] for machine in machines}
    for machine in machines:
        def intercept_resource_compare_log(cpu, address, size, data, target=machine):
            resource_compare_logs[target].append(cpu.reg_read(UC_PPC_REG_3))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, intercept_resource_compare_log,
                             begin=RESOURCE_COMPARE_LOGGER, end=RESOURCE_COMPARE_LOGGER)

    rng = random.Random(0xCFD24)
    float_bits = [0x00000000, 0x80000000, 0x3F800000, 0xBF800000,
                  0x00000001, 0x7F7FFFFF, 0x7FC12345, 0xFF800000,
                  0x41200000, 0xC1200000, 0x3EAAAAAB, 0x00800000]
    details = []
    for index in range(12):
        first_bits = float_bits[index]
        second_bits = float_bits[(index * 5 + 3) % len(float_bits)]
        initial_global = rng.getrandbits(32)
        initial_gprs = [rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_CR, 0x13579BDF)
            cpu.reg_write(UC_PPC_REG_CTR, 0x2468ACE0)
            cpu.reg_write(UC_PPC_REG_XER, 0x10203040)
            cpu.mem_write(OUTPUT, struct.pack(">I", initial_global))
            cpu.mem_write(FIRST, struct.pack(">I", first_bits))
            cpu.mem_write(SECOND, struct.pack(">I", second_bits))
            calls[machine].clear()
        original.cpu.emu_start(ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[SYMBOL], STOP, count=10000)
        if calls[original] != calls[candidate]:
            raise AssertionError({"case": index, "original_calls": calls[original], "candidate_calls": calls[candidate]})
        if [address for address, _ in calls[original]] != list(HELPERS):
            raise AssertionError({"case": index, "helper_order": calls[original]})
        if original.cpu.mem_read(OUTPUT, 4) != bytes(4) or candidate.cpu.mem_read(OUTPUT, 4) != bytes(4):
            raise AssertionError({"case": index, "output_global": "not cleared"})
        memory_start, memory_size = OUTPUT, SECOND + 4 - OUTPUT
        if original.cpu.mem_read(memory_start, memory_size) != candidate.cpu.mem_read(memory_start, memory_size):
            raise AssertionError({"case": index, "memory": "SDA state mismatch"})
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"case": index, "side": "candidate" if machine is candidate else "original", "pc": hex(machine.cpu.reg_read(UC_PPC_REG_PC))})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER,
                         *(UC_PPC_REG_0 + i for i in range(14, 32))):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"case": index, "register": register, "original": hex(a), "candidate": hex(b)})
        for fpr in range(32):
            a = original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            b = candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            if a != b:
                raise AssertionError({"case": index, "fpr": fpr, "original": hex(a), "candidate": hex(b)})
        details.append({"case": index, "first_float_bits": hex(first_bits),
                        "second_float_bits": hex(second_bits),
                        "helper_calls": [hex(address) for address, _ in calls[original]],
                        "global_cleared": True})

    reset_cases = 32
    for index in range(reset_cases):
        rng_state = random.Random(0xBCF60 + index)
        initial = bytes(rng_state.getrandbits(8) for _ in range(0x804))
        initial_gprs = [rng_state.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng_state.getrandbits(64) for _ in range(32)]
        reset_word = (0x801FC3A0, 0x80259F34)
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_CR, 0x24681357)
            cpu.reg_write(UC_PPC_REG_CTR, 0x13572468)
            cpu.reg_write(UC_PPC_REG_XER, 0x10203040)
            cpu.mem_write(reset_word[0], initial[:0x800])
            cpu.mem_write(reset_word[1], initial[0x800:0x804])
        original.cpu.emu_start(RESET_ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[RESET_SYMBOL], STOP, count=10000)
        if original.cpu.mem_read(0x801FC3A0, 0x800) != bytes(0x800):
            raise AssertionError({"reset_case": index, "side": "original", "records": "not cleared"})
        if candidate.cpu.mem_read(0x801FC3A0, 0x800) != bytes(0x800):
            raise AssertionError({"reset_case": index, "side": "candidate", "records": "not cleared"})
        if original.cpu.mem_read(0x80259F34, 4) != bytes(4) or candidate.cpu.mem_read(0x80259F34, 4) != bytes(4):
            raise AssertionError({"reset_case": index, "state_word": "not cleared"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_CR, UC_PPC_REG_XER,
                         *(UC_PPC_REG_0 + i for i in range(14, 32))):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"reset_case": index, "register": register,
                                      "original": hex(a), "candidate": hex(b)})
        for fpr in range(32):
            a = original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            b = candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            if a != b:
                raise AssertionError({"reset_case": index, "fpr": fpr,
                                      "original": hex(a), "candidate": hex(b)})

    pending_cases = 64
    for index in range(pending_cases):
        rng_state = random.Random(0xBFCC8 + index)
        initial_gprs = [rng_state.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng_state.getrandbits(64) for _ in range(32)]
        initial_flag = 0 if index % 2 == 0 else rng_state.getrandbits(32) or 1
        adjacent_word = rng_state.getrandbits(32)
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_CR, 0xA5A55A5A)
            cpu.reg_write(UC_PPC_REG_CTR, 0x5A5AA5A5)
            cpu.reg_write(UC_PPC_REG_XER, 0x10293847)
            cpu.mem_write(0x802583F8, struct.pack(">II", adjacent_word, initial_flag))
            pending_calls[machine].clear()
        original.cpu.emu_start(PENDING_ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[PENDING_SYMBOL], STOP, count=10000)
        if pending_calls[original] != pending_calls[candidate]:
            raise AssertionError({"pending_case": index, "calls": pending_calls})
        wanted_calls = 0 if initial_flag == 0 else 1
        if len(pending_calls[original]) != wanted_calls:
            raise AssertionError({"pending_case": index, "helper_calls": pending_calls[original]})
        if original.cpu.mem_read(0x802583F8, 8) != candidate.cpu.mem_read(0x802583F8, 8):
            raise AssertionError({"pending_case": index, "flag_memory": "mismatch"})
        if original.cpu.mem_read(0x802583FC, 4) != bytes(4) or candidate.cpu.mem_read(0x802583FC, 4) != bytes(4):
            raise AssertionError({"pending_case": index, "pending": "not cleared"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER,
                         *(UC_PPC_REG_0 + i for i in range(14, 32))):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"pending_case": index, "register": register,
                                      "original": hex(a), "candidate": hex(b)})
        for fpr in range(32):
            a = original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            b = candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            if a != b:
                raise AssertionError({"pending_case": index, "fpr": fpr,
                                      "original": hex(a), "candidate": hex(b)})
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP or candidate.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"pending_case": index, "return": "did not reach caller"})

    rng_cases = 128
    for index in range(rng_cases):
        rng_state = random.Random(0xBFD04 + index)
        seed = rng_state.getrandbits(32)
        initial = bytes(rng_state.getrandbits(8) for _ in range(624 * 4 + 16))
        initial_global = rng_state.getrandbits(32)
        initial_gprs = [rng_state.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng_state.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_CR, 0x6C5A3D21)
            cpu.reg_write(UC_PPC_REG_XER, 0x91827364)
            cpu.mem_write(0x80258930, initial)
            cpu.mem_write(0x80259710, struct.pack(">I", initial_global))
            cpu.reg_write(UC_PPC_REG_3, seed)
        original.cpu.emu_start(RNG_ENTRY, STOP, count=50000)
        candidate.cpu.emu_start(candidate.symbols[RNG_SYMBOL], STOP, count=50000)
        for start, size in ((0x80258930, 624 * 4 + 16), (0x80259710, 8)):
            if original.cpu.mem_read(start, size) != candidate.cpu.mem_read(start, size):
                raise AssertionError({"rng_case": index, "memory": hex(start)})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"rng_case": index, "register": register,
                                      "original": hex(a), "candidate": hex(b)})
        for fpr in range(32):
            a = original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            b = candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            if a != b:
                raise AssertionError({"rng_case": index, "fpr": fpr,
                                      "original": hex(a), "candidate": hex(b)})
        if original.cpu.reg_read(UC_PPC_REG_3) != candidate.cpu.reg_read(UC_PPC_REG_3):
            raise AssertionError({"rng_case": index, "return_value": "mismatch"})
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP or candidate.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"rng_case": index, "return": "did not reach caller"})

    twist_cases = []
    twist_indices = [0xFFFFFFFF, 0xFFFFFFFE, 0x80000000, 0, 1, 622, 623,
                     0x7FFFFFFF]
    twist_indices.extend(random.Random(0xBFD44).getrandbits(32) for _ in range(56))
    for case, initial_index in enumerate(twist_indices):
        rng_state = random.Random(0xF00000 + case)
        state_bytes = bytes(rng_state.getrandbits(8) for _ in range(624 * 4 + 16))
        index_neighbors = rng_state.getrandbits(32)
        cursor_neighbors = rng_state.getrandbits(32)
        initial_gprs = [rng_state.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng_state.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.mem_write(RNG_STATE, state_bytes)
            cpu.mem_write(RNG_INDEX, struct.pack(">II", initial_index, index_neighbors))
            cpu.mem_write(RNG_CURSOR, struct.pack(">II", 0x81400000, cursor_neighbors))
        original.cpu.emu_start(TWIST_ENTRY, STOP, count=100000)
        candidate.cpu.emu_start(candidate.symbols[TWIST_SYMBOL], STOP, count=100000)
        for start, size in ((RNG_STATE, len(state_bytes)), (RNG_INDEX, 8), (RNG_CURSOR, 8)):
            if original.cpu.mem_read(start, size) != candidate.cpu.mem_read(start, size):
                raise AssertionError({"twist_case": case, "initial_index": hex(initial_index),
                                     "memory": hex(start)})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"twist_case": case, "register": register,
                                      "original": hex(a), "candidate": hex(b)})
        for fpr in range(32):
            a, b = (original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr),
                    candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr))
            if a != b:
                raise AssertionError({"twist_case": case, "fpr": fpr})
        if original.cpu.reg_read(UC_PPC_REG_3) != candidate.cpu.reg_read(UC_PPC_REG_3):
            raise AssertionError({"twist_case": case, "return_value": "mismatch"})
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP or candidate.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"twist_case": case, "return": "did not reach caller"})
        twist_cases.append(case)

    next_cases = []
    next_indices = [0, 1, 2, 623, 624, 0xFFFFFFFF, 0xFFFFFFFE,
                    0x80000000, 0x7FFFFFFF]
    next_indices.extend(random.Random(0xBFEB8).getrandbits(32) for _ in range(119))
    for case, initial_counter in enumerate(next_indices):
        rng_state = random.Random(0xC00000 + case)
        state_bytes = bytes(rng_state.getrandbits(8) for _ in range(624 * 4 + 16))
        cursor_index = rng_state.randrange(624)
        index_neighbors = rng_state.getrandbits(32)
        cursor_neighbors = rng_state.getrandbits(32)
        initial_gprs = [rng_state.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng_state.getrandbits(64) for _ in range(32)]
        cursor = RNG_STATE + cursor_index * 4
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.mem_write(RNG_STATE, state_bytes)
            cpu.mem_write(RNG_INDEX, struct.pack(">II", initial_counter, index_neighbors))
            cpu.mem_write(RNG_CURSOR, struct.pack(">II", cursor, cursor_neighbors))
        original.cpu.emu_start(NEXT_ENTRY, STOP, count=100000)
        candidate.cpu.emu_start(candidate.symbols[NEXT_SYMBOL], STOP, count=100000)
        for start, size in ((RNG_STATE, len(state_bytes)), (RNG_INDEX, 8), (RNG_CURSOR, 8)):
            if original.cpu.mem_read(start, size) != candidate.cpu.mem_read(start, size):
                raise AssertionError({"next_case": case, "initial_counter": hex(initial_counter),
                                     "memory": hex(start)})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"next_case": case, "register": register,
                                      "original": hex(a), "candidate": hex(b)})
        for fpr in range(32):
            a, b = (original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr),
                    candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr))
            if a != b:
                raise AssertionError({"next_case": case, "fpr": fpr})
        if original.cpu.reg_read(UC_PPC_REG_3) != candidate.cpu.reg_read(UC_PPC_REG_3):
            raise AssertionError({"next_case": case, "return_value": "mismatch"})
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP or candidate.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"next_case": case, "return": "did not reach caller"})
        next_cases.append(case)

    float_cases = [0x00000000, 0x80000000, 0x3F000000, 0xBF000000,
                   0x3F7FFFFF, 0x3F800000, 0x3F800001, 0x40000000,
                   0xBF800000, 0x7F7FFFFF, 0xFF7FFFFF, 0x7F800000,
                   0xFF800000, 0x7FC00000, 0xFFC00000]
    float_cases.extend(random.Random(0xBFF34).getrandbits(32) for _ in range(49))
    for wrapper_index, (entry, symbol, format_string) in enumerate((
            (PRIMARY_ENTRY, PRIMARY_SYMBOL, 0x800F8C8C),
            (SECONDARY_ENTRY, SECONDARY_SYMBOL, 0x800F8CAC))):
        for case, value_bits in enumerate(float_cases):
            rng_state = random.Random(0xD00000 + wrapper_index * 256 + case)
            initial_gprs = [rng_state.getrandbits(32) for _ in range(32)]
            initial_fprs = [rng_state.getrandbits(64) for _ in range(32)]
            initial_outputs = struct.pack(">IIII", *(rng_state.getrandbits(32) for _ in range(4)))
            value = struct.unpack(">f", struct.pack(">I", value_bits))[0]
            fpr_value = struct.unpack(">Q", struct.pack(">d", value))[0]
            for machine in machines:
                cpu = machine.cpu
                for register in range(32):
                    cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                    cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
                cpu.reg_write(UC_PPC_REG_1, STACK)
                cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
                cpu.reg_write(UC_PPC_REG_LR, STOP)
                cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
                cpu.reg_write(UC_PPC_REG_CR, 0x12345678)
                cpu.reg_write(UC_PPC_REG_XER, 0x89ABCDEF)
                cpu.reg_write(UC_PPC_REG_FPR1, fpr_value)
                cpu.mem_write(0x80259718, initial_outputs)
                logger_calls[machine].clear()
            original.cpu.emu_start(entry, STOP, count=10000)
            candidate.cpu.emu_start(candidate.symbols[symbol], STOP, count=10000)
            if logger_calls[original] != [format_string] or logger_calls[candidate] != [format_string]:
                raise AssertionError({"wrapper": symbol, "case": case,
                                      "original_log": logger_calls[original],
                                      "candidate_log": logger_calls[candidate]})
            if original.cpu.mem_read(0x80259718, 16) != candidate.cpu.mem_read(0x80259718, 16):
                raise AssertionError({"wrapper": symbol, "case": case, "output_memory": "mismatch"})
            for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                             UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
                a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
                if a != b:
                    raise AssertionError({"wrapper": symbol, "case": case,
                                          "register": register, "original": hex(a),
                                          "candidate": hex(b)})
            for fpr in range(25, 32):
                a, b = (original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr),
                        candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr))
                if a != b:
                    raise AssertionError({"wrapper": symbol, "case": case, "fpr": fpr})
            if original.cpu.reg_read(UC_PPC_REG_PC) != STOP or candidate.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"wrapper": symbol, "case": case, "return": "did not reach caller"})

    mode_values = list(range(256)) + [-2147483648, -2147483647, -2, -1,
                                      256, 257, 0x7FFFFFFF]
    mode_values.extend(random.Random(0xBFFC4).getrandbits(32) for _ in range(128))
    for case, mode_word in enumerate(mode_values):
        rng_state = random.Random(0xE00000 + case)
        initial_gprs = [rng_state.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng_state.getrandbits(64) for _ in range(32)]
        initial_state = struct.pack(">IIII", *(rng_state.getrandbits(32) for _ in range(4)))
        mode = mode_word & 0xFFFFFFFF
        if mode & 0x80000000:
            signed_mode = mode - 0x100000000
        else:
            signed_mode = mode
        if signed_mode == 0:
            expected_calls = [(CONFIGURE_MODE, 0), (SELECT_MODE, 0)]
            expected_state = 0
        elif signed_mode in (1, 2):
            expected_calls = [(CONFIGURE_MODE, 0), (SELECT_MODE, 1)]
            expected_state = 1
        elif signed_mode == 3:
            expected_calls = [(CONFIGURE_MODE, 1), (SELECT_MODE, 2)]
            expected_state = 3
        elif 4 <= signed_mode <= 6:
            expected_calls = [(CONFIGURE_MODE, 2), (SELECT_MODE, 3)]
            expected_state = 4
        else:
            expected_calls = []
            expected_state = None
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x7E6D5C4B)
            cpu.reg_write(UC_PPC_REG_3, mode)
            cpu.mem_write(0x80259718, initial_state)
            logger_calls[machine].clear()
            mode_calls[machine].clear()
        original.cpu.emu_start(MODE_ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[MODE_SYMBOL], STOP, count=10000)
        for machine in machines:
            if logger_calls[machine] != [0x800F8CD4]:
                raise AssertionError({"mode_case": case, "side": "original" if machine is original else "candidate",
                                     "logger": logger_calls[machine]})
            if mode_calls[machine] != expected_calls:
                raise AssertionError({"mode_case": case, "mode": signed_mode,
                                     "side": "original" if machine is original else "candidate",
                                     "calls": mode_calls[machine], "expected": expected_calls})
            expected_memory = bytearray(initial_state)
            if expected_state is not None:
                expected_memory[8:12] = struct.pack(">I", expected_state)
            if machine.cpu.mem_read(0x80259718, 16) != bytes(expected_memory):
                raise AssertionError({"mode_case": case, "mode": signed_mode,
                                     "state": "unexpected global memory"})
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"mode_case": case, "return": "did not reach caller"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"mode_case": case, "register": register,
                                      "original": hex(a), "candidate": hex(b)})
        for fpr in range(32):
            a, b = original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr), candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            if a != b:
                raise AssertionError({"mode_case": case, "fpr": fpr})

    resource_cases = 0
    resource_handles = [0, 0x80262000, 0x80262004, 0x80262008, 0x8026200C]
    for handle in resource_handles:
        for validity in (0, 1, -1):
            resource_cases += 1
            rng = random.Random(0xC00A0 ^ handle ^ (validity & 0xFFFFFFFF))
            initial_gprs = [rng.getrandbits(32) for _ in range(32)]
            initial_fprs = [rng.getrandbits(64) for _ in range(32)]
            for machine in machines:
                cpu = machine.cpu
                for register in range(32):
                    cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                    cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
                cpu.reg_write(UC_PPC_REG_1, STACK)
                cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
                cpu.reg_write(UC_PPC_REG_LR, STOP)
                cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
                cpu.reg_write(UC_PPC_REG_XER, 0x31415926)
                cpu.reg_write(UC_PPC_REG_3, handle)
                resource_results[machine] = validity
                resource_calls[machine].clear()
                logger_calls[machine].clear()
            original.cpu.emu_start(RESOURCE_ENTRY, STOP, count=10000)
            candidate.cpu.emu_start(candidate.symbols[RESOURCE_SYMBOL], STOP, count=10000)
            expected = [] if handle == 0 else [("validity", handle)]
            if handle != 0 and validity == 0:
                expected_logger = [0x800F8D44]
            else:
                expected_logger = []
            expected.append(("register", RESOURCE_CALLBACK, handle))
            for machine in machines:
                if resource_calls[machine] != expected:
                    raise AssertionError({"resource_case": (hex(handle), validity),
                                          "side": "original" if machine is original else "candidate",
                                          "calls": resource_calls[machine], "expected": expected})
                if logger_calls[machine] != expected_logger:
                    raise AssertionError({"resource_case": (hex(handle), validity),
                                          "side": "original" if machine is original else "candidate",
                                          "logger": logger_calls[machine], "expected": expected_logger})
                if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                    raise AssertionError({"resource_case": (hex(handle), validity), "return": "not reached"})
            for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                             UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
                if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                    raise AssertionError({"resource_case": (hex(handle), validity), "register": register})
            for fpr in range(32):
                if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                    raise AssertionError({"resource_case": (hex(handle), validity), "fpr": fpr})

    notify_cases = 32
    notify_flags = [0, 1, 2, 0xFFFFFFFF] + [random.Random(0xC015C + i).getrandbits(32)
                                                   for i in range(notify_cases - 4)]
    object_address = 0x802043B0
    for case, flag in enumerate(notify_flags):
        rng = random.Random(0xC015C ^ flag)
        initial_gprs = [rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x11223344)
            cpu.mem_write(0x8025973C, struct.pack(">I", flag))
            logger_args[machine].clear()
            notify_calls[machine].clear()
        original.cpu.emu_start(NOTIFY_ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[NOTIFY_SYMBOL], STOP, count=10000)
        expected_log = [(0x800F8D80, object_address)]
        expected_notify = [object_address] if flag != 0 else []
        for machine in machines:
            if logger_args[machine] != expected_log:
                raise AssertionError({"notify_case": case, "side": "original" if machine is original else "candidate",
                                     "logger": logger_args[machine], "expected": expected_log})
            if notify_calls[machine] != expected_notify:
                raise AssertionError({"notify_case": case, "side": "original" if machine is original else "candidate",
                                     "notify": notify_calls[machine], "expected": expected_notify})
            if machine.cpu.mem_read(0x8025973C, 4) != struct.pack(">I", flag):
                raise AssertionError({"notify_case": case, "state": "flag changed"})
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"notify_case": case, "return": "not reached"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"notify_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"notify_case": case, "fpr": fpr})

    init_object_cases = 64
    init_rng = random.Random(0xC00FC)
    object_address = 0x802043B0
    object_size = 0x160
    for case in range(init_object_cases):
        initial_object = bytes(init_rng.getrandbits(8) for _ in range(object_size))
        initial_global = bytes(init_rng.getrandbits(8) for _ in range(24))
        initial_gprs = [init_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [init_rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x55667788)
            cpu.mem_write(object_address, initial_object)
            cpu.mem_write(0x80259718, initial_global)
            resource_results[machine] = 1
            resource_calls[machine].clear()
            logger_calls[machine].clear()
            logger_args[machine].clear()
        original.cpu.emu_start(INIT_OBJECT_ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[INIT_OBJECT_SYMBOL], STOP, count=10000)
        expected_object = bytearray(initial_object)
        expected_object[0x13C] = 0
        for offset, value in ((0x140, 0), (0x144, 0), (0x148, 0x3C23D70A),
                              (0x14C, 0), (0x150, 0)):
            expected_object[offset:offset + 4] = struct.pack(">I", value)
        expected_global = bytearray(initial_global)
        expected_global[0x10:0x14] = struct.pack(">I", 1)
        for machine in machines:
            if machine.cpu.mem_read(object_address, object_size) != bytes(expected_object):
                raise AssertionError({"init_object_case": case,
                                      "side": "original" if machine is original else "candidate",
                                      "object": "field initialization mismatch"})
            if machine.cpu.mem_read(0x80259718, 24) != bytes(expected_global):
                raise AssertionError({"init_object_case": case, "state": "global flag mismatch"})
            if resource_calls[machine] != [("validity", object_address),
                                           ("register", RESOURCE_CALLBACK, object_address)]:
                raise AssertionError({"init_object_case": case,
                                      "side": "original" if machine is original else "candidate",
                                      "resource_calls": resource_calls[machine]})
            if logger_calls[machine] or logger_args[machine]:
                raise AssertionError({"init_object_case": case, "unexpected_logger": logger_args[machine]})
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"init_object_case": case, "return": "not reached"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"init_object_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"init_object_case": case, "fpr": fpr})

    vector_orient_cases = 96
    vector_rng = random.Random(0xC01D0)
    orient_inputs = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, -1.0, 0.0),
                     (0.0, 0.0, 2.0), (-3.0, 4.0, -12.0), (1.0e-20, -2.0e-20, 3.0e-20)]
    orient_inputs += [tuple(vector_rng.uniform(-100.0, 100.0) for _ in range(3))
                      for _ in range(vector_orient_cases - len(orient_inputs))]
    orient_input_address = 0x80262000
    orient_state_address = 0x80204510
    for case, vector in enumerate(orient_inputs):
        encoded = struct.pack(">fff", *vector)
        rng = random.Random(0xC01D0 + case)
        initial_state = bytes(rng.getrandbits(8) for _ in range(0x30))
        initial_gprs = [rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0xA5A55A5A)
            cpu.reg_write(UC_PPC_REG_3, orient_input_address)
            cpu.mem_write(orient_input_address, encoded)
            cpu.mem_write(orient_state_address, initial_state)
        original.cpu.emu_start(VECTOR_ORIENT_ENTRY, STOP, count=20000)
        candidate.cpu.emu_start(candidate.symbols[VECTOR_ORIENT_SYMBOL], STOP, count=20000)
        original_state = original.cpu.mem_read(orient_state_address, len(initial_state))
        candidate_state = candidate.cpu.mem_read(orient_state_address, len(initial_state))
        if original_state != candidate_state:
            raise AssertionError({"vector_orient_case": case, "vector": vector,
                                  "original": original_state.hex(), "candidate": candidate_state.hex()})
        if original.cpu.mem_read(orient_input_address, 12) != encoded or candidate.cpu.mem_read(orient_input_address, 12) != encoded:
            raise AssertionError({"vector_orient_case": case, "input": "modified"})
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"vector_orient_case": case, "return": "not reached"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"vector_orient_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"vector_orient_case": case, "fpr": fpr})

    shutdown_cases = 32
    shutdown_flags = [0, 1, 2, 0xFFFFFFFF] + [random.Random(0x036C + i).getrandbits(32)
                                                    for i in range(shutdown_cases - 4)]
    for case, flag in enumerate(shutdown_flags):
        rng = random.Random(0x036C ^ flag)
        initial_gprs = [rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x89ABCDEF)
            cpu.mem_write(0x80259730, struct.pack(">I", flag))
            shutdown_calls[machine].clear()
        original.cpu.emu_start(SHUTDOWN_ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[SHUTDOWN_SYMBOL], STOP, count=10000)
        expected_calls = list(SHUTDOWN_SERVICES) if flag != 0 else []
        for machine in machines:
            if shutdown_calls[machine] != expected_calls:
                raise AssertionError({"shutdown_case": case,
                                      "side": "original" if machine is original else "candidate",
                                      "calls": shutdown_calls[machine], "expected": expected_calls})
            if machine.cpu.mem_read(0x80259730, 4) != struct.pack(">I", flag):
                raise AssertionError({"shutdown_case": case, "flag": "modified"})
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"shutdown_case": case, "return": "not reached"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"shutdown_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"shutdown_case": case, "fpr": fpr})

    shutdown_sequence_cases = 32
    sequence_flags = [0, 1, 2, 0xFFFFFFFF] + [random.Random(0x300 + i).getrandbits(32)
                                                   for i in range(shutdown_sequence_cases - 4)]
    for case, flag in enumerate(sequence_flags):
        rng = random.Random(0x300 ^ flag)
        initial_gprs = [rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng.getrandbits(64) for _ in range(32)]
        initial_globals = bytes(rng.getrandbits(8) for _ in range(32))
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0xFEDCBA98)
            cpu.mem_write(0x80259718, initial_globals)
            cpu.mem_write(0x80259730, struct.pack(">I", flag))
            logger_calls[machine].clear()
            logger_args[machine].clear()
            shutdown_sequence_calls[machine].clear()
            shutdown_sequence_intercept_enabled[machine] = True
        original.cpu.emu_start(SHUTDOWN_SEQUENCE_ENTRY, STOP, count=20000)
        candidate.cpu.emu_start(candidate.symbols[SHUTDOWN_SEQUENCE_SYMBOL], STOP, count=20000)
        for machine in machines:
            shutdown_sequence_intercept_enabled[machine] = False
        active = flag != 0
        expected_logs = [0x800F8E10, 0x800F8E28] if active else [0x800F8E10]
        expected_calls = [SHUTDOWN_SEQUENCE_SERVICES[0]]
        if active:
            expected_calls += list(SHUTDOWN_SEQUENCE_SERVICES[1:])
        expected_globals = bytearray(initial_globals)
        expected_globals[0x18:0x1C] = struct.pack(">I", flag)
        if active:
            expected_globals[0x18:0x1C] = bytes(4)
        for machine in machines:
            if logger_calls[machine] != expected_logs:
                raise AssertionError({"shutdown_sequence_case": case,
                                      "side": "original" if machine is original else "candidate",
                                      "logs": logger_calls[machine], "expected": expected_logs})
            if shutdown_sequence_calls[machine] != expected_calls:
                raise AssertionError({"shutdown_sequence_case": case,
                                      "side": "original" if machine is original else "candidate",
                                      "calls": shutdown_sequence_calls[machine], "expected": expected_calls})
            if machine.cpu.mem_read(0x80259718, 32) != bytes(expected_globals):
                raise AssertionError({"shutdown_sequence_case": case, "globals": "unexpected state"})
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"shutdown_sequence_case": case, "return": "not reached"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"shutdown_sequence_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"shutdown_sequence_case": case, "fpr": fpr})

    core_init_cases = 64
    core_rng = random.Random(0xC023C)
    for case in range(core_init_cases):
        busy = case >= core_init_cases // 2
        initial_active = (core_rng.getrandbits(32) | 1) if busy else 0
        active_mode = 0 if case % 2 == 0 else core_rng.getrandbits(32)
        saved_argument, resource_key = core_rng.getrandbits(32), core_rng.getrandbits(32)
        service_argument, final_value = core_rng.getrandbits(32), core_rng.getrandbits(32)
        rng = random.Random(0xC023C ^ case)
        initial_globals = bytes(rng.getrandbits(8) for _ in range(16))
        initial_globals = bytearray(initial_globals)
        initial_globals[0:4] = struct.pack(">I", initial_active)
        initial_final = struct.pack(">I", rng.getrandbits(32))
        initial_gprs = [rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0xCAFED00D)
            for register, value in zip((UC_PPC_REG_3, UC_PPC_REG_0 + 4, UC_PPC_REG_0 + 5,
                                        UC_PPC_REG_0 + 6, UC_PPC_REG_0 + 7),
                                       (active_mode, saved_argument, resource_key,
                                        service_argument, final_value)):
                cpu.reg_write(register, value)
            cpu.mem_write(0x80259730, bytes(initial_globals))
            cpu.mem_write(0x80259D74, initial_final)
            logger_calls[machine].clear()
            core_init_calls[machine].clear()
            core_init_intercept_enabled[machine] = True
        original.cpu.emu_start(CORE_INIT_ENTRY, STOP, count=30000)
        candidate.cpu.emu_start(candidate.symbols[CORE_INIT_SYMBOL], STOP, count=30000)
        for machine in machines:
            core_init_intercept_enabled[machine] = False
        expected_logs = [0x800F8DC8, 0x800F8DE0] if busy else [0x800F8DC8]
        if busy:
            expected_calls = []
        else:
            expected_calls = [CORE_INIT_SERVICES[0], CORE_INIT_SERVICES[1],
                              CORE_INIT_SERVICES[2], CORE_INIT_SERVICES[3],
                              CORE_INIT_SERVICES[4]]
            if active_mode != 0:
                expected_calls.append(CORE_INIT_SERVICES[5])
            expected_calls.extend(CORE_INIT_SERVICES[6:])
        expected_state = bytearray(initial_globals)
        expected_final = initial_final
        if not busy:
            expected_state = bytearray(struct.pack(">IIII", 1, saved_argument,
                                                     0xCAFEBABE, active_mode))
            expected_final = struct.pack(">I", final_value)
        for machine in machines:
            calls = core_init_calls[machine]
            if logger_calls[machine] != expected_logs:
                raise AssertionError({"core_init_case": case,
                                      "side": "original" if machine is original else "candidate",
                                      "logs": logger_calls[machine], "expected": expected_logs})
            if [call[0] for call in calls] != expected_calls:
                raise AssertionError({"core_init_case": case,
                                      "side": "original" if machine is original else "candidate",
                                      "calls": calls, "expected_addresses": expected_calls})
            if not busy:
                expected_arguments = ((CORE_INIT_SERVICES[0], resource_key, saved_argument),
                                      (CORE_INIT_SERVICES[3], service_argument),
                                      (CORE_INIT_SERVICES[6], service_argument),
                                      (CORE_INIT_SERVICES[7], service_argument))
                for expected in expected_arguments:
                    actual = next(call for call in calls if call[0] == expected[0])
                    if actual[1:len(expected)] != expected[1:]:
                        raise AssertionError({"core_init_case": case, "service_args": actual,
                                              "expected": expected})
            if machine.cpu.mem_read(0x80259730, 16) != bytes(expected_state):
                raise AssertionError({"core_init_case": case, "state": "global block mismatch"})
            if machine.cpu.mem_read(0x80259D74, 4) != expected_final:
                raise AssertionError({"core_init_case": case, "final": "global mismatch"})
            expected_return = 0 if busy else 1
            if machine.cpu.reg_read(UC_PPC_REG_3) != expected_return:
                raise AssertionError({"core_init_case": case,
                                      "return_value": machine.cpu.reg_read(UC_PPC_REG_3),
                                      "expected": expected_return})
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"core_init_case": case, "return": "not reached"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"core_init_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"core_init_case": case, "fpr": fpr})

    normalize_cases = 128
    normalize_rng = random.Random(0xC0EE4)
    normalize_vectors = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, -1.0, 0.0),
                         (0.0, 0.0, 1.0), (3.0, 4.0, 12.0),
                         (1.0e-30, -2.0e-30, 3.0e-30),
                         (float("inf"), 1.0, -1.0),
                         (float("nan"), 1.0, -1.0)]
    normalize_vectors += [tuple(normalize_rng.uniform(-100000.0, 100000.0) for _ in range(3))
                          for _ in range(normalize_cases - len(normalize_vectors))]
    normalize_address = 0x80262000
    for case, vector in enumerate(normalize_vectors):
        vector_bytes = struct.pack(">fff", *vector)
        guard = struct.pack(">I", normalize_rng.getrandbits(32))
        initial = vector_bytes + guard
        rng = random.Random(0xC0EE4 ^ case)
        initial_gprs = [rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x13572468)
            cpu.reg_write(UC_PPC_REG_3, normalize_address)
            cpu.mem_write(normalize_address, initial)
        original.cpu.emu_start(NORMALIZE_ENTRY, STOP, count=20000)
        candidate.cpu.emu_start(candidate.symbols[NORMALIZE_SYMBOL], STOP, count=20000)
        original_result = original.cpu.mem_read(normalize_address, 16)
        candidate_result = candidate.cpu.mem_read(normalize_address, 16)
        if original_result != candidate_result:
            raise AssertionError({"normalize_case": case, "vector": vector,
                                  "original": original_result.hex(), "candidate": candidate_result.hex()})
        if original_result[12:] != guard:
            raise AssertionError({"normalize_case": case, "guard": "modified"})
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"normalize_case": case, "return": "not reached"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"normalize_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"normalize_case": case, "fpr": fpr})

    float_convert_cases = 128
    convert_rng = random.Random(0xC0E60)
    convert_bits = [0x00000000, 0x80000000, 0x3CA3D709, 0x3CA3D70A, 0x3CA3D70B,
                    0x3D4CCCCD, 0x3E800000, 0x3F000000, 0x3F800000, 0x40000000,
                    0x41200000, 0x42C80000, 0xBF800000, 0xC1200000,
                    0x7F800000, 0xFF800000, 0x7FC12345]
    convert_bits += [struct.unpack(">I", struct.pack(">f", convert_rng.uniform(0.0201, 100.0)))[0]
                     for _ in range(float_convert_cases - len(convert_bits))]
    for case, bits in enumerate(convert_bits):
        value = struct.unpack(">f", struct.pack(">I", bits))[0]
        fpr_value = struct.unpack(">Q", struct.pack(">d", float(value)))[0]
        rng = random.Random(0xC0E60 ^ case)
        initial_gprs = [rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x24681357)
            cpu.reg_write(UC_PPC_REG_FPR1, fpr_value)
        original.cpu.emu_start(FLOAT_CONVERT_ENTRY, STOP, count=30000)
        candidate.cpu.emu_start(candidate.symbols[FLOAT_CONVERT_SYMBOL], STOP, count=30000)
        original_result = original.cpu.reg_read(UC_PPC_REG_3)
        candidate_result = candidate.cpu.reg_read(UC_PPC_REG_3)
        if original_result != candidate_result:
            raise AssertionError({"float_convert_case": case, "bits": hex(bits),
                                  "original": hex(original_result), "candidate": hex(candidate_result)})
        threshold = struct.unpack(">f", struct.pack(">f", 0.02))[0]
        if value < threshold and original_result != 0xFFFFD8F0:
            raise AssertionError({"float_convert_case": case, "threshold": value,
                                  "result": hex(original_result)})
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"float_convert_case": case, "return": "not reached"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"float_convert_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"float_convert_case": case, "fpr": fpr})

    state_reset_cases = 64
    state_reset_rng = random.Random(0xC0C48)
    table_base, state_base = 0x80208D18, 0x80259718
    one_bits = struct.pack(">I", 0x3F800000)
    for case in range(state_reset_cases):
        table_initial = bytes(state_reset_rng.getrandbits(8) for _ in range(264))
        state_initial = bytes(state_reset_rng.getrandbits(8) for _ in range(72))
        fixture_rng = random.Random(0xC0C48000 ^ case)
        initial_gprs = [fixture_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [fixture_rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x31415926)
            cpu.mem_write(table_base, table_initial)
            cpu.mem_write(state_base, state_initial)
        original.cpu.emu_start(STATE_RESET_ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[STATE_RESET_SYMBOL], STOP, count=10000)
        table_expected = table_initial[:4] + bytes(256) + table_initial[260:]
        state_expected = bytearray(state_initial)
        for offset, value in ((0, one_bits), (4, one_bits), (16, bytes(4)),
                              (36, bytes(4)), (64, bytes(4)), (68, bytes(4))):
            state_expected[offset:offset + 4] = value
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"state_reset_case": case, "return": "not reached"})
            if machine.cpu.mem_read(table_base, 264) != table_expected:
                raise AssertionError({"state_reset_case": case, "table": "unexpected contents"})
            if machine.cpu.mem_read(state_base, 72) != bytes(state_expected):
                raise AssertionError({"state_reset_case": case, "state": "unexpected contents"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"state_reset_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"state_reset_case": case, "fpr": fpr})

    resource_compare_cases = 64
    resource_compare_rng = random.Random(0xC0BF0)
    resource_compare_addr = 0x80263000
    for case in range(resource_compare_cases):
        resource_bytes = bytearray(resource_compare_rng.getrandbits(8) for _ in range(0x1B8))
        high = resource_compare_rng.getrandbits(16)
        low = resource_compare_rng.getrandbits(16)
        resource_bytes[0x1B2:0x1B4] = struct.pack(">H", high)
        resource_bytes[0x1B4:0x1B6] = struct.pack(">H", low)
        packed = (high << 16) | low
        thresholds = [packed, (packed + 1) & 0xFFFFFFFF,
                      (packed - 1) & 0xFFFFFFFF, resource_compare_rng.getrandbits(32)]
        threshold = thresholds[case % len(thresholds)]
        null_resource = (case % 8 == 0)
        initial_gprs = [resource_compare_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [resource_compare_rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x27182818)
            cpu.reg_write(UC_PPC_REG_3, 0 if null_resource else resource_compare_addr)
            cpu.reg_write(UC_PPC_REG_0 + 4, threshold)
            cpu.mem_write(resource_compare_addr, bytes(resource_bytes))
            resource_compare_logs[machine].clear()
        original.cpu.emu_start(RESOURCE_COMPARE_ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[RESOURCE_COMPARE_SYMBOL], STOP, count=10000)
        if original.cpu.reg_read(UC_PPC_REG_3) != candidate.cpu.reg_read(UC_PPC_REG_3):
            raise AssertionError({"resource_compare_case": case,
                                  "original": original.cpu.reg_read(UC_PPC_REG_3),
                                  "candidate": candidate.cpu.reg_read(UC_PPC_REG_3)})
        expected_result = 0 if null_resource else int(packed >= threshold)
        if original.cpu.reg_read(UC_PPC_REG_3) != expected_result:
            raise AssertionError({"resource_compare_case": case, "expected": expected_result,
                                  "actual": original.cpu.reg_read(UC_PPC_REG_3),
                                  "threshold": hex(threshold), "packed": hex(packed)})
        expected_logs = [0x800F8E90] if null_resource else []
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"resource_compare_case": case, "return": "not reached"})
            if resource_compare_logs[machine] != expected_logs:
                raise AssertionError({"resource_compare_case": case,
                                      "logs": resource_compare_logs[machine]})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"resource_compare_case": case, "register": register})

    object_cleanup_cases = 32
    cleanup_rng = random.Random(0xC0C90)
    states_base, objects_base = 0x80208D1C, 0x80204E1C
    object_bytes = 64 * 0x98
    state_bytes = 64 * 4
    for case in range(object_cleanup_cases):
        statuses = [cleanup_rng.getrandbits(8) for _ in range(64)]
        if case == 0:
            statuses = list(range(64))
        elif case == 1:
            statuses = [2] * 64
        elif case == 2:
            statuses = [3] * 64
        elif case == 3:
            statuses = [1 if i % 2 == 0 else 4 for i in range(64)]
        status_fixture = b"GUAR" + b"".join(struct.pack(">I", v) for v in statuses) + b"TAIL"
        object_fixture = bytes(cleanup_rng.getrandbits(8) for _ in range(object_bytes + 16))
        initial_gprs = [cleanup_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [cleanup_rng.getrandbits(64) for _ in range(32)]
        expected_calls = []
        expected_objects = bytearray(object_fixture)
        for index, state in enumerate(statuses):
            if 2 <= state <= 3:
                obj = objects_base + index * 0x98
                expected_calls.extend(((OBJECT_CLEANUP_SERVICES[0], obj, None),
                                       (OBJECT_CLEANUP_SERVICES[1], obj, 0),
                                       (OBJECT_CLEANUP_SERVICES[2], 0x800F90A4, index)))
                offset = 8 + index * 0x98 + 0x94
                expected_objects[offset:offset + 4] = bytes(4)
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x16180339)
            cpu.mem_write(states_base - 4, status_fixture)
            cpu.mem_write(objects_base - 8, object_fixture)
            object_cleanup_calls[machine].clear()
        original.cpu.emu_start(OBJECT_CLEANUP_ENTRY, STOP, count=50000)
        candidate.cpu.emu_start(candidate.symbols[OBJECT_CLEANUP_SYMBOL], STOP, count=50000)
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"object_cleanup_case": case, "return": "not reached"})
            normalized_calls = [(address, arg3, None if address == OBJECT_CLEANUP_SERVICES[0] else arg4)
                                for address, arg3, arg4 in object_cleanup_calls[machine]]
            if normalized_calls != expected_calls:
                raise AssertionError({"object_cleanup_case": case,
                                      "calls": normalized_calls,
                                      "expected": expected_calls})
            if machine.cpu.mem_read(objects_base - 8, len(object_fixture)) != bytes(expected_objects):
                raise AssertionError({"object_cleanup_case": case, "object_memory": "unexpected contents"})
            if machine.cpu.mem_read(states_base - 4, len(status_fixture)) != status_fixture:
                raise AssertionError({"object_cleanup_case": case, "state_table": "modified"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"object_cleanup_case": case, "register": register})

    natural_log_cases = 384
    natural_log_rng = random.Random(0xC7A24)
    natural_log_bits = [0x0000000000000000, 0x8000000000000000,
                        0x0000000000000001, 0x000FFFFFFFFFFFFF,
                        0x0010000000000000, 0x3FE0000000000000,
                        0x3FEFFFFFFFFFFFFF, 0x3FF0000000000000,
                        0x3FF0000000000001, 0x4000000000000000,
                        0x7FEFFFFFFFFFFFFF, 0x7FF0000000000000,
                        0xFFF0000000000000, 0x7FF8000000001234,
                        0xBFF0000000000000, 0x3FF640A2BACA2D41]
    natural_log_bits += [0x3FF0000000000000 | natural_log_rng.getrandbits(52)
                         for _ in range(128)]
    natural_log_bits += [0x3FE0000000000000 | natural_log_rng.getrandbits(52)
                         for _ in range(128)]
    natural_log_bits += [natural_log_rng.getrandbits(64)
                         for _ in range(natural_log_cases - len(natural_log_bits))]
    for case, bits in enumerate(natural_log_bits):
        fixture_rng = random.Random(0xC7A24000 ^ case)
        initial_gprs = [fixture_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [fixture_rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0xABCDEF01)
            cpu.reg_write(UC_PPC_REG_FPR1, bits)
        original.cpu.emu_start(NATURAL_LOG_ENTRY, STOP, count=30000)
        candidate.cpu.emu_start(candidate.symbols[NATURAL_LOG_SYMBOL], STOP, count=30000)
        original_result = original.cpu.reg_read(UC_PPC_REG_FPR1)
        candidate_result = candidate.cpu.reg_read(UC_PPC_REG_FPR1)
        if original_result != candidate_result:
            raise AssertionError({"natural_log_case": case, "input": hex(bits),
                                  "original": hex(original_result),
                                  "candidate": hex(candidate_result)})
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"natural_log_case": case, "return": "not reached"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"natural_log_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"natural_log_case": case, "fpr": fpr})

    log10_cases = 128
    log10_rng = random.Random(0xC78F8)
    log10_bits = [0x0000000000000000, 0x8000000000000000,
                  0x0000000000000001, 0x000FFFFFFFFFFFFF,
                  0x0010000000000000, 0x3FF0000000000000,
                  0x4000000000000000, 0x3FE0000000000000,
                  0x7FEFFFFFFFFFFFFF, 0x7FF0000000000000,
                  0xFFF0000000000000, 0x7FF8000000001234,
                  0xBFF0000000000000]
    log10_bits += [log10_rng.getrandbits(63) for _ in range(log10_cases - len(log10_bits))]
    for case, bits in enumerate(log10_bits):
        value_bits = struct.pack(">Q", bits)
        fixture_rng = random.Random(0xC78F8000 ^ case)
        initial_gprs = [fixture_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [fixture_rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x76543210)
            cpu.reg_write(UC_PPC_REG_FPR1, struct.unpack(">Q", value_bits)[0])
        original.cpu.emu_start(LOG10_ENTRY, STOP, count=30000)
        candidate.cpu.emu_start(candidate.symbols[LOG10_SYMBOL], STOP, count=30000)
        original_result = original.cpu.reg_read(UC_PPC_REG_FPR1)
        candidate_result = candidate.cpu.reg_read(UC_PPC_REG_FPR1)
        if original_result != candidate_result:
            raise AssertionError({"log10_case": case, "input": hex(bits),
                                  "original": hex(original_result),
                                  "candidate": hex(candidate_result)})
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"log10_case": case, "return": "not reached"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"log10_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"log10_case": case, "fpr": fpr})

    stream_init_cases = 64
    stream_init_rng = random.Random(0xC7DC4)
    stream_object = 0x80264000
    for case in range(stream_init_cases):
        initial = bytes(stream_init_rng.getrandbits(8) for _ in range(0x70))
        flags = stream_init_rng.getrandbits(16)
        object_type = stream_init_rng.getrandbits(16)
        context = stream_init_rng.getrandbits(32)
        fixture_rng = random.Random(0xC7DC4000 ^ case)
        initial_gprs = [fixture_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [fixture_rng.getrandbits(64) for _ in range(32)]
        expected = bytearray(initial)
        for offset, value in ((0x00, 0), (0x04, 0), (0x08, 0), (0x10, 0),
                              (0x18, 0), (0x20, 0x800C8678), (0x24, 0x800C86DC),
                              (0x28, 0x800C874C), (0x2C, 0x800C87B0),
                              (0x1C, stream_object), (0x5C, context)):
            expected[offset:offset + 4] = struct.pack(">I", value)
        expected[0x0C:0x0E] = struct.pack(">H", flags)
        expected[0x0E:0x10] = struct.pack(">H", object_type)
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0xABC13579)
            cpu.reg_write(UC_PPC_REG_3, stream_object)
            cpu.reg_write(UC_PPC_REG_0 + 4, flags)
            cpu.reg_write(UC_PPC_REG_0 + 5, object_type)
            cpu.reg_write(UC_PPC_REG_0 + 6, context)
            cpu.mem_write(stream_object, initial)
        original.cpu.emu_start(STREAM_INIT_ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[STREAM_INIT_SYMBOL], STOP, count=10000)
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"stream_init_case": case, "return": "not reached"})
            if machine.cpu.mem_read(stream_object, len(initial)) != bytes(expected):
                raise AssertionError({"stream_init_case": case, "object": "unexpected contents"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"stream_init_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"stream_init_case": case, "fpr": fpr})

    stream_bundle_cases = 64
    bundle_rng = random.Random(0xC7E20)
    bundle_object = 0x80266000
    bundle_size = 0x320
    descriptor_addr = 0x80229B20
    for case in range(stream_bundle_cases):
        initial = bytes(bundle_rng.getrandbits(8) for _ in range(bundle_size))
        global_initial = bytes(bundle_rng.getrandbits(8) for _ in range(16))
        fixture_rng = random.Random(0xC7E20000 ^ case)
        initial_gprs = [fixture_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [fixture_rng.getrandbits(64) for _ in range(32)]
        expected = bytearray(initial)
        def put_word(offset, value):
            expected[offset:offset + 4] = struct.pack(">I", value)
        put_word(0x38, 1)
        put_word(0x3C, 0x800C7ED0)
        for offset, flags, kind in ((0x1E4, 4, 0), (0x244, 9, 1), (0x2A4, 10, 2)):
            put_word(offset + 0x00, 0)
            put_word(offset + 0x04, 0)
            put_word(offset + 0x08, 0)
            put_word(offset + 0x10, 0)
            expected[offset + 0x0C:offset + 0x0E] = struct.pack(">H", flags)
            expected[offset + 0x0E:offset + 0x10] = struct.pack(">H", kind)
            put_word(offset + 0x18, 0)
            put_word(offset + 0x1C, bundle_object + offset)
            put_word(offset + 0x20, 0x800C8678)
            put_word(offset + 0x24, 0x800C86DC)
            put_word(offset + 0x28, 0x800C874C)
            put_word(offset + 0x2C, 0x800C87B0)
            put_word(offset + 0x5C, bundle_object)
        put_word(0x1D8, descriptor_addr)
        put_word(0x1DC, 3)
        put_word(0x1E0, bundle_object + 0x1E4)
        descriptor_expected = struct.pack(">III", 0, 10, 0x80229760) + global_initial[12:]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x98765432)
            cpu.reg_write(UC_PPC_REG_3, bundle_object)
            cpu.mem_write(bundle_object, initial)
            cpu.mem_write(descriptor_addr, global_initial)
        original.cpu.emu_start(STREAM_BUNDLE_ENTRY, STOP, count=30000)
        candidate.cpu.emu_start(candidate.symbols[STREAM_BUNDLE_SYMBOL], STOP, count=30000)
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"stream_bundle_case": case, "return": "not reached"})
            if machine.cpu.mem_read(bundle_object, bundle_size) != bytes(expected):
                actual_object = machine.cpu.mem_read(bundle_object, bundle_size)
                first_diff = next(i for i, (a, b) in enumerate(zip(actual_object, expected)) if a != b)
                raise AssertionError({"stream_bundle_case": case, "object_offset": hex(first_diff),
                                      "actual": actual_object[first_diff:first_diff+16].hex(),
                                      "expected": bytes(expected[first_diff:first_diff+16]).hex()})
            if machine.cpu.mem_read(descriptor_addr, 16) != descriptor_expected:
                raise AssertionError({"stream_bundle_case": case, "descriptor": "unexpected contents"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"stream_bundle_case": case, "register": register})
        for fpr in range(14, 32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"stream_bundle_case": case, "fpr": fpr})

    dispatch_cases = 64
    dispatch_rng = random.Random(0xC82DC)
    dispatch_context = 0x8026C000
    first_node, second_node, third_node = dispatch_context + 0x1D8, 0x8026C800, 0x8026CC00
    item_bases = (0x8026D000, 0x8026E000, 0x8026F000)
    for case in range(dispatch_cases):
        node_count = 1 + case % 3
        counts = [case % 6 for _ in range(node_count)]
        if case % 8 == 0:
            counts[0] = 0
        if case % 11 == 0:
            counts[-1] = 0xFFFFFFFF
        links = [first_node, second_node, third_node][:node_count]
        nodes = {first_node: bytearray(12), second_node: bytearray(12), third_node: bytearray(12)}
        records = []
        for node_index, (node, count) in enumerate(zip(links, counts)):
            next_node = links[node_index + 1] if node_index + 1 < node_count else 0
            struct.pack_into(">III", nodes[node], 0, next_node, count, item_bases[node_index])
            signed_count = count if count < 0x80000000 else count - 0x100000000
            item_count = min(signed_count, 6) if signed_count > 0 else 0
            for item_index in range(item_count):
                record = bytearray(dispatch_rng.getrandbits(8) for _ in range(0x60))
                status = dispatch_rng.choice([0, 0, 1, 2, 0x8000, 0xFFFF])
                struct.pack_into(">H", record, 0x0C, status)
                records.append((item_bases[node_index] + item_index * 0x60, bytes(record), status))
        expected_callbacks = [address for address, _, status in records if status != 0]
        callback_results = [dispatch_rng.getrandbits(32) for _ in expected_callbacks]
        expected_result = 0
        for result in callback_results:
            expected_result |= result
        initial_gprs = [dispatch_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [dispatch_rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0x7654ABCD)
            cpu.reg_write(UC_PPC_REG_3, dispatch_context)
            cpu.reg_write(UC_PPC_REG_0 + 4, LIST_CALLBACK)
            for node, data in nodes.items():
                cpu.mem_write(node, bytes(data))
            for address, record, _ in records:
                cpu.mem_write(address, record)
            dispatch_callback_calls[machine].clear()
            dispatch_callback_results[machine] = list(callback_results)
            dispatch_callback_indices[machine] = 0
            stream_read_report_intercept_enabled[machine] = False
        original.cpu.emu_start(CALLBACK_DISPATCH_ENTRY, STOP, count=50000)
        candidate.cpu.emu_start(candidate.symbols[CALLBACK_DISPATCH_SYMBOL], STOP, count=50000)
        for machine in machines:
            stream_read_report_intercept_enabled[machine] = True
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"dispatch_case": case, "return": "not reached"})
            if machine.cpu.reg_read(UC_PPC_REG_3) != expected_result:
                raise AssertionError({"dispatch_case": case,
                                      "result": hex(machine.cpu.reg_read(UC_PPC_REG_3)),
                                      "expected": hex(expected_result)})
            if dispatch_callback_calls[machine] != expected_callbacks:
                raise AssertionError({"dispatch_case": case,
                                      "callbacks": dispatch_callback_calls[machine],
                                      "expected": expected_callbacks})
            for node, data in nodes.items():
                if machine.cpu.mem_read(node, 12) != bytes(data):
                    raise AssertionError({"dispatch_case": case, "node": hex(node), "modified": True})
            for address, record, _ in records:
                if machine.cpu.mem_read(address, 0x60) != record:
                    raise AssertionError({"dispatch_case": case, "record": hex(address), "modified": True})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"dispatch_case": case, "register": register})

    stream_read_cases = 96
    stream_read_rng = random.Random(0xC7CD0)
    stream_object, stream_context = 0x80268000, 0x80269000
    default_context_global = 0x802594CC
    for case in range(stream_read_cases):
        if case < 8:
            flags = (0, 8, 9, 10, 11, 12, 15, 0x48)[case]
            position = (1, 100, 100, 100, 100, 100, 100, 100)[case]
            prior_position = (200, 0, 200, 200, 200, 200, 200, 200)[case]
            requested = 80
            results = ([0], [10, 10, 10], [0], [-1], [20, 20, 60], [100], [100], [100])[case]
            context_initialized = case != 7
        else:
            flags = stream_read_rng.getrandbits(8)
            position = stream_read_rng.getrandbits(32)
            prior_position = stream_read_rng.getrandbits(32)
            requested = stream_read_rng.getrandbits(32)
            results = [stream_read_rng.choice([-1, 0, 1, 7, 20, 100]) for _ in range(8)]
            context_initialized = (case % 5 != 0)
        null_stream = case == 0
        use_default_context = case in (1, 2)
        stream_initial = bytearray(stream_read_rng.getrandbits(8) for _ in range(0x70))
        struct.pack_into(">I", stream_initial, 0, prior_position)
        struct.pack_into(">H", stream_initial, 0x0C, flags)
        struct.pack_into(">I", stream_initial, 0x10, position)
        struct.pack_into(">I", stream_initial, 0x14, requested)
        struct.pack_into(">I", stream_initial, 0x1C, 0x8026A000)
        struct.pack_into(">I", stream_initial, 0x24, STREAM_READ_CALLBACK)
        struct.pack_into(">I", stream_initial, 0x5C, 0 if use_default_context else stream_context)
        context_initial = bytearray(stream_read_rng.getrandbits(8) for _ in range(0x320))
        struct.pack_into(">I", context_initial, 0x38, 1 if context_initialized else 0)
        default_context_initial = bytearray(stream_read_rng.getrandbits(8) for _ in range(0x320))
        struct.pack_into(">I", default_context_initial, 0x38, 1)
        for context_fixture in (context_initial, default_context_initial):
            struct.pack_into(">III", context_fixture, 0x1D8, 0, 0, 0)
        if case == 0:
            struct.pack_into(">III", default_context_initial, 0x1D8, 0, 2, 0x8026C000)
        global_initial = struct.pack(">I", 0x8026B000)
        fixture_rng = random.Random(0xC7CD0000 ^ case)
        initial_gprs = [fixture_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [fixture_rng.getrandbits(64) for _ in range(32)]
        expected_stream = bytearray(stream_initial)
        if use_default_context:
            struct.pack_into(">I", expected_stream, 0x5C, 0x8026B000)
        expected_calls = []
        expected_reports = []
        expected_return = 0
        if not null_stream:
            if flags & 8 and position != 0:
                struct.pack_into(">I", expected_stream, 0, position)
                length = requested if (flags & 3) == 0 else 0
                struct.pack_into(">I", expected_stream, 8, length)
                remaining = (prior_position - position) & 0xFFFFFFFF
                if remaining & 0x80000000:
                    remaining -= 0x100000000
                if remaining > 0:
                    offset = position
                    for response in results + [0]:
                        expected_calls.append((0x8026A000, offset & 0xFFFFFFFF,
                                               remaining & 0xFFFFFFFF))
                        if response <= 0:
                            expected_return = 0xFFFFFFFF
                            flags_after = flags | 0x40
                            struct.pack_into(">H", expected_stream, 0x0C, flags_after)
                            break
                        offset = (offset + response) & 0xFFFFFFFF
                        remaining -= response
                        if remaining <= 0:
                            break
                # The DOL call loop is controlled by prior_position-position; requested is the stored size.
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0xABCDEF98)
            cpu.mem_write(stream_object, bytes(stream_initial))
            cpu.mem_write(stream_context, bytes(context_initial))
            cpu.mem_write(0x8026B000, bytes(default_context_initial))
            if case == 0:
                for item_index, item_flags in enumerate((1, 2)):
                    record = bytearray(0x60)
                    struct.pack_into(">H", record, 0x0C, item_flags)
                    struct.pack_into(">I", record, 0x5C, 0x8026B000)
                    cpu.mem_write(0x8026C000 + item_index * 0x60, bytes(record))
            cpu.mem_write(default_context_global, global_initial)
            stream_read_calls[machine].clear()
            stream_read_reports[machine].clear()
            stream_read_results[machine] = list(results)
            stream_read_indices[machine] = 0
            stream_read_report_intercept_enabled[machine] = not null_stream
            cpu.reg_write(UC_PPC_REG_3, 0 if null_stream else stream_object)
        original.cpu.emu_start(STREAM_READ_ENTRY, STOP, count=50000)
        candidate.cpu.emu_start(candidate.symbols[STREAM_READ_SYMBOL], STOP, count=50000)
        for machine in machines:
            stream_read_report_intercept_enabled[machine] = True
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"stream_read_case": case, "return": "not reached"})
            if machine.cpu.reg_read(UC_PPC_REG_3) != expected_return:
                raise AssertionError({"stream_read_case": case, "return_value": hex(machine.cpu.reg_read(UC_PPC_REG_3)),
                                      "expected": hex(expected_return)})
            if machine.cpu.mem_read(stream_object, len(stream_initial)) != bytes(expected_stream):
                actual = machine.cpu.mem_read(stream_object, len(stream_initial))
                first_diff = next(i for i,(a,b) in enumerate(zip(actual,expected_stream)) if a != b)
                raise AssertionError({"stream_read_case": case, "stream_offset": hex(first_diff),
                                      "actual": actual[first_diff:first_diff+8].hex(),
                                      "expected": bytes(expected_stream[first_diff:first_diff+8]).hex()})
            if stream_read_calls[machine] != expected_calls:
                raise AssertionError({"stream_read_case": case, "calls": stream_read_calls[machine],
                                      "expected": expected_calls})
            if stream_read_reports[machine] != expected_reports:
                raise AssertionError({"stream_read_case": case, "reports": stream_read_reports[machine],
                                      "expected": expected_reports})
            if case == 0:
                records_expected = bytearray(0xC0)
                for item_index, item_flags in enumerate((1, 2)):
                    struct.pack_into(">H", records_expected, item_index * 0x60 + 0x0C, item_flags)
                    struct.pack_into(">I", records_expected, item_index * 0x60 + 0x5C, 0x8026B000)
                records_after = machine.cpu.mem_read(0x8026C000, 0xC0)
                if records_after != bytes(records_expected):
                    raise AssertionError({"stream_read_case": case, "dispatched_records": "modified"})
        if not null_stream:
            active_context = 0x8026B000 if use_default_context else stream_context
            if original.cpu.mem_read(active_context, 0x320) != candidate.cpu.mem_read(active_context, 0x320):
                raise AssertionError({"stream_read_case": case, "context": "candidate mismatch"})
            if original.cpu.mem_read(0x80229B20, 16) != candidate.cpu.mem_read(0x80229B20, 16):
                raise AssertionError({"stream_read_case": case, "descriptor": "candidate mismatch"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"stream_read_case": case, "register": register})

    file_transfer_cases = 64
    file_transfer_rng = random.Random(0xC7298)
    file_object_transfer, transfer_buffer = 0x8026B500, 0x8026B800
    for case in range(file_transfer_cases):
        start_status = 0 if case % 5 == 0 else 1
        sync_complete = (case % 5 == 1)
        callback_mask = (case % 3) + 1
        trigger = 1 + (case % 4)
        object_data = bytes(file_transfer_rng.getrandbits(8) for _ in range(0x60))
        buffer_data = bytes(file_transfer_rng.getrandbits(8) for _ in range(0x80))
        size = file_transfer_rng.getrandbits(32)
        offset = file_transfer_rng.getrandbits(32)
        fixture_rng = random.Random(0xC7298000 ^ case)
        initial_gprs = [fixture_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [fixture_rng.getrandbits(64) for _ in range(32)]
        callback_ptrs = ((FILE_CALLBACK_A if callback_mask & 1 else 0),
                         (FILE_CALLBACK_B if callback_mask & 2 else 0))
        expected_callback_calls = []
        if start_status != 0 and not sync_complete:
            count = 0
            while True:
                if callback_ptrs[0]:
                    expected_callback_calls.append(FILE_CALLBACK_A)
                    count += 1
                if callback_ptrs[1]:
                    expected_callback_calls.append(FILE_CALLBACK_B)
                    count += 1
                if count >= trigger:
                    break
        expected_done = int(start_status != 0 and (sync_complete or bool(expected_callback_calls)))
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0xC7298ABC)
            cpu.reg_write(UC_PPC_REG_3, file_object_transfer)
            cpu.reg_write(UC_PPC_REG_0 + 4, transfer_buffer)
            cpu.reg_write(UC_PPC_REG_0 + 5, size)
            cpu.reg_write(UC_PPC_REG_0 + 6, offset)
            cpu.mem_write(file_object_transfer, object_data)
            cpu.mem_write(transfer_buffer, buffer_data)
            cpu.mem_write(FILE_IO_GLOBAL, struct.pack(">III", 0xDEADBEEF,
                                                      callback_ptrs[0], callback_ptrs[1]))
            file_chunk_reads[machine].clear()
            file_transfer_callback_calls[machine].clear()
            file_transfer_fill_buffer[machine] = False
            file_transfer_start_status[machine] = start_status
            file_transfer_sync_completion[machine] = sync_complete
            file_transfer_callback_trigger[machine] = trigger
        original.cpu.emu_start(FILE_TRANSFER_ENTRY, STOP, count=50000)
        candidate.cpu.emu_start(candidate.symbols[FILE_TRANSFER_SYMBOL], STOP, count=50000)
        expected_start = [(file_object_transfer + 4, transfer_buffer, size, offset,
                           FILE_COMPLETE_CALLBACK, 2)]
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"file_transfer_case": case, "return": "not reached"})
            if machine.cpu.reg_read(UC_PPC_REG_3) != start_status:
                raise AssertionError({"file_transfer_case": case,
                                      "return_value": machine.cpu.reg_read(UC_PPC_REG_3),
                                      "expected": start_status})
            if file_chunk_reads[machine] != expected_start:
                raise AssertionError({"file_transfer_case": case, "start_call": file_chunk_reads[machine],
                                      "expected": expected_start})
            if file_transfer_callback_calls[machine] != expected_callback_calls:
                raise AssertionError({"file_transfer_case": case,
                                      "callbacks": file_transfer_callback_calls[machine],
                                      "expected": expected_callback_calls})
            if machine.cpu.mem_read(FILE_IO_GLOBAL, 12) != struct.pack(">III", expected_done,
                                                                       callback_ptrs[0], callback_ptrs[1]):
                raise AssertionError({"file_transfer_case": case, "global_state": "unexpected contents"})
            if machine.cpu.mem_read(transfer_buffer, len(buffer_data)) != buffer_data:
                raise AssertionError({"file_transfer_case": case, "buffer": "modified"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"file_transfer_case": case, "register": register})

    file_read_cases = 96
    file_read_rng = random.Random(0xC733C)
    file_object, destination = 0x8026A800, 0x80271000
    staging = 0x80209760
    file_fixtures = [(0, 0, 0), (0, 1, 0x100), (1, 1, 0x100),
                     (2, 2, 0x100), (3, 3, 0x100), (1, 16, 0x100),
                     (2, 0x1FFFF, 0x40000), (3, 0x1FFFD, 0x40000),
                     (1, 0x20000, 0x50000), (3, 0x20001, 0x50000),
                     (2, 0x40010, 0x60000), (3, 0x40000, 0x60000),
                     (5, 64, 20), (9, 100, 104), (0x1FFFE, 0x100, 0x20010)]
    file_fixtures += [(file_read_rng.randrange(0, 0x20000),
                       file_read_rng.randrange(0, 0x50000),
                       file_read_rng.randrange(0x20000, 0x80000))
                      for _ in range(file_read_cases - len(file_fixtures))]
    for case, (position, request_size, file_size) in enumerate(file_fixtures):
        object_initial = bytearray(file_read_rng.getrandbits(8) for _ in range(0x60))
        struct.pack_into(">I", object_initial, 0x38, file_size)
        struct.pack_into(">I", object_initial, 0x40, position)
        destination_initial = bytes(file_read_rng.getrandbits(8) for _ in range(0x50000))
        alignment = position & 3
        read_position = position - alignment
        remaining = (request_size + alignment) & 0xFFFFFFFF
        if ((read_position + remaining) & 0xFFFFFFFF) > file_size:
            remaining = (file_size - read_position) & 0xFFFFFFFF
        expected_read_calls = []
        expected_copy_calls = []
        copied = 0
        output_offset = 0
        source_alignment = alignment
        left = remaining
        read_at = read_position
        while left > 0x20000:
            expected_read_calls.append((file_object + 4, staging, 0x20000, read_at, FILE_COMPLETE_CALLBACK, 2))
            length = 0x20000 - source_alignment
            expected_copy_calls.append((destination + output_offset, staging + source_alignment, length))
            output_offset += length
            copied += length
            left -= 0x20000
            read_at += 0x20000
            source_alignment = 0
        padded = (left + 0x1F) & ~0x1F
        expected_read_calls.append((file_object + 4, staging, padded, read_at, FILE_COMPLETE_CALLBACK, 2))
        final_size = left - source_alignment
        expected_copy_calls.append((destination + output_offset, staging + source_alignment, final_size))
        copied += final_size
        expected_object = bytearray(object_initial)
        struct.pack_into(">I", expected_object, 0x40, (position + copied) & 0xFFFFFFFF)
        expected_destination = bytearray(destination_initial)
        for index in range(copied):
            expected_destination[index] = (position + index) & 0xFF
        initial_gprs = [file_read_rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [file_read_rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_XER, 0xC733CABC)
            cpu.reg_write(UC_PPC_REG_3, file_object)
            cpu.reg_write(UC_PPC_REG_0 + 4, request_size)
            cpu.reg_write(UC_PPC_REG_0 + 5, destination)
            cpu.mem_write(file_object, bytes(object_initial))
            cpu.mem_write(destination, destination_initial)
            cpu.mem_write(FILE_IO_GLOBAL, bytes(12))
            file_transfer_fill_buffer[machine] = True
            file_transfer_start_status[machine] = 1
            file_transfer_sync_completion[machine] = True
            file_transfer_callback_calls[machine].clear()
            file_chunk_reads[machine].clear()
            file_copy_calls[machine].clear()
        original.cpu.emu_start(FILE_READ_ENTRY, STOP, count=50000)
        candidate.cpu.emu_start(candidate.symbols[FILE_READ_SYMBOL], STOP, count=50000)
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"file_read_case": case, "return": "not reached"})
            if machine.cpu.reg_read(UC_PPC_REG_3) != copied:
                raise AssertionError({"file_read_case": case, "return_value": machine.cpu.reg_read(UC_PPC_REG_3),
                                      "expected": copied})
            if machine.cpu.mem_read(file_object, len(object_initial)) != bytes(expected_object):
                raise AssertionError({"file_read_case": case, "file_object": "unexpected contents"})
            if machine.cpu.mem_read(destination, len(destination_initial)) != bytes(expected_destination):
                actual = machine.cpu.mem_read(destination, len(destination_initial))
                first_diff = next(i for i, (a, b) in enumerate(zip(actual, expected_destination)) if a != b)
                raise AssertionError({"file_read_case": case, "destination_offset": hex(first_diff),
                                      "actual": actual[first_diff:first_diff+8].hex(),
                                      "expected": bytes(expected_destination[first_diff:first_diff+8]).hex()})
            if file_chunk_reads[machine] != expected_read_calls:
                raise AssertionError({"file_read_case": case, "read_calls": file_chunk_reads[machine],
                                      "expected": expected_read_calls})
            if file_copy_calls[machine] != expected_copy_calls:
                raise AssertionError({"file_read_case": case, "copy_calls": file_copy_calls[machine],
                                      "expected": expected_copy_calls})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_XER, *(UC_PPC_REG_0 + i for i in range(14, 32))):
            if original.cpu.reg_read(register) != candidate.cpu.reg_read(register):
                raise AssertionError({"file_read_case": case, "register": register})

    inputs = ["research/frontend_misc_candidates.cpp", "research/frontend_misc_candidates.ld",
              "tools/verify_frontend_misc_init.py", "tools/ppc_harness.py",
              "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "cases": len(details) + reset_cases + pending_cases + rng_cases + len(twist_cases) + len(next_cases) + 2 * len(float_cases) + len(mode_values) + resource_cases + notify_cases + init_object_cases + vector_orient_cases + shutdown_cases + shutdown_sequence_cases + core_init_cases + normalize_cases + float_convert_cases + state_reset_cases + resource_compare_cases + object_cleanup_cases + log10_cases + natural_log_cases + stream_init_cases + stream_bundle_cases + stream_read_cases + dispatch_cases + file_read_cases + file_transfer_cases,
              "calls_compared": {SYMBOL: len(details), RESET_SYMBOL: reset_cases,
                                 PENDING_SYMBOL: pending_cases, RNG_SYMBOL: rng_cases,
                                 TWIST_SYMBOL: len(twist_cases), NEXT_SYMBOL: len(next_cases),
                                 PRIMARY_SYMBOL: len(float_cases), SECONDARY_SYMBOL: len(float_cases),
                                 MODE_SYMBOL: len(mode_values), RESOURCE_SYMBOL: resource_cases,
                                 NOTIFY_SYMBOL: notify_cases,
                                 INIT_OBJECT_SYMBOL: init_object_cases,
                                 VECTOR_ORIENT_SYMBOL: vector_orient_cases,
                                 SHUTDOWN_SYMBOL: shutdown_cases,
                                 SHUTDOWN_SEQUENCE_SYMBOL: shutdown_sequence_cases,
                                 CORE_INIT_SYMBOL: core_init_cases,
                                 NORMALIZE_SYMBOL: normalize_cases,
                                 FLOAT_CONVERT_SYMBOL: float_convert_cases,
                                 STATE_RESET_SYMBOL: state_reset_cases,
                                 RESOURCE_COMPARE_SYMBOL: resource_compare_cases,
                                 OBJECT_CLEANUP_SYMBOL: object_cleanup_cases,
                                 LOG10_SYMBOL: log10_cases,
                                 NATURAL_LOG_SYMBOL: natural_log_cases,
                                 STREAM_INIT_SYMBOL: stream_init_cases,
                                 STREAM_BUNDLE_SYMBOL: stream_bundle_cases,
                                 STREAM_READ_SYMBOL: stream_read_cases,
                                 CALLBACK_DISPATCH_SYMBOL: dispatch_cases,
                                 FILE_READ_SYMBOL: file_read_cases,
                                 FILE_TRANSFER_SYMBOL: file_transfer_cases,
                                 },
              "per_function_addresses": {SYMBOL: ENTRY, RESET_SYMBOL: RESET_ENTRY,
                                         PENDING_SYMBOL: PENDING_ENTRY, RNG_SYMBOL: RNG_ENTRY,
                                         TWIST_SYMBOL: TWIST_ENTRY, NEXT_SYMBOL: NEXT_ENTRY,
                                         PRIMARY_SYMBOL: PRIMARY_ENTRY, SECONDARY_SYMBOL: SECONDARY_ENTRY,
                                         MODE_SYMBOL: MODE_ENTRY, RESOURCE_SYMBOL: RESOURCE_ENTRY,
                                         NOTIFY_SYMBOL: NOTIFY_ENTRY,
                                         INIT_OBJECT_SYMBOL: INIT_OBJECT_ENTRY,
                                         VECTOR_ORIENT_SYMBOL: VECTOR_ORIENT_ENTRY,
                                         SHUTDOWN_SYMBOL: SHUTDOWN_ENTRY,
                                         SHUTDOWN_SEQUENCE_SYMBOL: SHUTDOWN_SEQUENCE_ENTRY,
                                         CORE_INIT_SYMBOL: CORE_INIT_ENTRY,
                                         NORMALIZE_SYMBOL: NORMALIZE_ENTRY,
                                         FLOAT_CONVERT_SYMBOL: FLOAT_CONVERT_ENTRY,
                                         STATE_RESET_SYMBOL: STATE_RESET_ENTRY,
                                         RESOURCE_COMPARE_SYMBOL: RESOURCE_COMPARE_ENTRY,
                                         OBJECT_CLEANUP_SYMBOL: OBJECT_CLEANUP_ENTRY,
                                         LOG10_SYMBOL: LOG10_ENTRY,
                                         NATURAL_LOG_SYMBOL: NATURAL_LOG_ENTRY,
                                         STREAM_INIT_SYMBOL: STREAM_INIT_ENTRY,
                                         STREAM_BUNDLE_SYMBOL: STREAM_BUNDLE_ENTRY,
                                         STREAM_READ_SYMBOL: STREAM_READ_ENTRY,
                                         CALLBACK_DISPATCH_SYMBOL: CALLBACK_DISPATCH_ENTRY,
                                         FILE_READ_SYMBOL: FILE_READ_ENTRY,
                                         FILE_TRANSFER_SYMBOL: FILE_TRANSFER_ENTRY,
                                         }, "cases_detail": details,
              "dependencies_by_function": {SYMBOL: ["func_800D076C", "func_800D0764"],
                                           PENDING_SYMBOL: ["func_800C15E8"],
                                           PRIMARY_SYMBOL: ["func_800C03A8"],
                                           SECONDARY_SYMBOL: ["func_800C03A8"],
                                           MODE_SYMBOL: ["func_800C03A8", "func_800CB160", "func_800CDC5C"],
                                           RESOURCE_SYMBOL: ["func_800CD99C", "func_800C03A8", "func_800CAA38"],
                                           NOTIFY_SYMBOL: ["func_800C03A8", "func_800CDA08"],
                                           INIT_OBJECT_SYMBOL: ["func_800C00A0", "func_800CD99C", "func_800CAA38"],
                                           VECTOR_ORIENT_SYMBOL: ["func_800C0EE4"],
                                           SHUTDOWN_SYMBOL: ["func_800C5504", "func_800C2310", "func_800C6974", "func_800C2FB8", "func_800C1D04"],
                                           SHUTDOWN_SEQUENCE_SYMBOL: ["func_800C03A8", "func_800C0C90", "func_800C015C", "func_800C10AC", "func_800CFD58", "func_800CDC58", "func_800CA08C"],
                                           CORE_INIT_SYMBOL: ["func_800C03A8", "func_800C0DAC", "func_800C0C48", "func_800C0518", "func_800C233C", "func_800C4928", "func_800C00FC", "func_800C60C0", "func_800C0F9C"],
                                           NORMALIZE_SYMBOL: ["sqrt"],
                                           FLOAT_CONVERT_SYMBOL: ["func_800C78F8"],
                                           RESOURCE_COMPARE_SYMBOL: ["func_8008254C"],
                                           OBJECT_CLEANUP_SYMBOL: ["func_800C44A8", "func_800C51CC", "func_800C0460"],
                                           LOG10_SYMBOL: ["func_800C7A24"],
                                           NATURAL_LOG_SYMBOL: [],
                                           STREAM_INIT_SYMBOL: [],
                                           STREAM_BUNDLE_SYMBOL: ["func_800C7DC4"],
                                           STREAM_READ_SYMBOL: ["func_800C7E20", "func_800C82DC", "stream read callback"],
                                           CALLBACK_DISPATCH_SYMBOL: ["indirect callback"],
                                           FILE_READ_SYMBOL: ["func_800C7298", "memcpy"],
                                           FILE_TRANSFER_SYMBOL: ["DVDReadAsyncPrio", "func_800C7274", "registered completion callbacks"]},
              "scope": "Compares frontend setup/reset/pending-reset routines; RNG seeding, twist/refill, next-word consumption, and float parameter wrappers; func_800BFFC4 mode routing; func_800C00A0 handle validation/logging/callback registration; func_800C015C conditional notification; func_800C00FC global object initialization and callback registration; func_800C01D0 vector orientation; func_800C036C's active-state gated shutdown service order; func_800C0300's logged conditional shutdown sequence; func_800C023C's re-entry guard and service graph setup; func_800C0EE4 in-place vector normalization with the original DOL sqrt routine; func_800C0E60 thresholded conversion through the original DOL math helper; func_800C0C48 table/global reset; func_800C0BF0 packed-resource threshold comparison and null handling; func_800C0C90 state-gated object cleanup loop; func_800C78F8 common logarithm and func_800C7A24 natural logarithm with exponent reduction and polynomial evaluation; and func_800C7DC4 embedded stream object initialization; and func_800C7E20 stream bundle construction and descriptor setup; and func_800C7CD0 stream read position and error handling; and func_800C82DC linked callback-list dispatch with OR-reduced results; and func_800C733C aligned, chunked file reads with file-size clipping and position updates; and func_800C7298 asynchronous read startup, completion polling, and callback order. Other external helper/service bodies are intercepted at their entries. Comparisons cover state, input boundaries, service order/arguments, output memory, stack, and preserved state.",
              "source_sha256": {p: sha(ROOT / p) for p in inputs},
              "elf_path": "build/research/frontend_misc_candidates.elf", "elf_sha256": sha(elf)}
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(details) + reset_cases + pending_cases + rng_cases + len(twist_cases) + len(next_cases) + 2 * len(float_cases) + len(mode_values) + resource_cases + notify_cases + init_object_cases + vector_orient_cases + shutdown_cases + shutdown_sequence_cases + core_init_cases + normalize_cases + float_convert_cases + state_reset_cases + resource_compare_cases + object_cleanup_cases + log10_cases + natural_log_cases + stream_init_cases + stream_bundle_cases + stream_read_cases + dispatch_cases + file_read_cases + file_transfer_cases,
                      "report": str(report_path)}, indent=2))


if __name__ == "__main__":
    run()

