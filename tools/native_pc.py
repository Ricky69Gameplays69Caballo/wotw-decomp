"""Binary adapter for testing native code against the original PowerPC routines."""
import atexit
import hashlib
import json
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FUNCTION_ORDER = [
    "DUN_sgenrand__FUi", "func_800049D4", "DUN_frand__Fv", "func_80004BBC",
    "func_80004BE0", "DUN_RandomNumber__Fii", "__13CEventManager",
    "ResetClockAndQueues__13CEventManager", "ResetAll__13CEventManager",
    "ResetEventHandlers__13CEventManager", "ClearDelayedQueue__13CEventManager",
    "AttachEventHandler__13CEventManagerUiPFUiUiUi_v", "PostEvent__13CEventManagerUiUiUi",
    "AddDelayedEventToQueue__13CEventManagerUiUiUiUi",
    "PostEventFrameDelayed__13CEventManagerUiUiUiUi", "InformNewGameFrame__13CEventManager",
]
REGION, MANAGER, CONFIG = 0x81200000, 0x81200100, 0x81201000
STATE, INDEX = 0x80192480, 0x800fb5c0


def validate_native_build(executable):
    executable = executable.resolve(strict=True)
    manifest = json.loads((executable.parent / "build.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "built" or not manifest.get("source_sha256"):
        raise ValueError("Native executable has no successful build manifest with source hashes")
    sha256 = hashlib.sha256(executable.read_bytes()).hexdigest()
    if sha256 != manifest["executable_sha256"]:
        raise ValueError("Native executable differs from its build manifest")
    for source, expected in manifest["source_sha256"].items():
        if hashlib.sha256((ROOT / source).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Native executable is stale for {source}; rebuild it")
    return executable, manifest, sha256


class NativeProcess:
    def __init__(self, executable):
        self.executable, _, self.sha256 = validate_native_build(executable)
        self.process = subprocess.Popen([str(self.executable), "--serve"], stdin=subprocess.PIPE,
                                         stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        atexit.register(self.close)
        _, pointers, _ = self.request(4)
        words = struct.unpack("<18I", pointers)
        self.callback_pointers, self.event_pointers = words[:8], words[8:]

    def read_exact(self, size):
        value = self.process.stdout.read(size)
        if len(value) != size:
            code = self.process.poll()
            raise RuntimeError(f"Native core ended unexpectedly (code {code}); short response")
        return value

    def request(self, operation, address=0, length=0, args=(), payload=b""):
        if len(args) > 5:
            raise ValueError("Native protocol supports at most five arguments")
        words = [operation, address, length, *[v & 0xffffffff for v in args]]
        words += [0] * (8 - len(words))
        self.process.stdin.write(struct.pack("<8I", *words) + payload)
        self.process.stdin.flush()
        status, result, size, count = struct.unpack("<4I", self.read_exact(16))
        if size > 4096 or count > 4096:
            raise RuntimeError("Native response exceeds protocol limits")
        data = self.read_exact(size)
        traces = [struct.unpack("<4I", self.read_exact(16)) for _ in range(count)]
        if status:
            raise RuntimeError(f"Native core protocol status {status}")
        return result, data, traces

    def close(self):
        if self.process.poll() is None:
            self.process.stdin.close()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()


class NativeMemory:
    def __init__(self, backend):
        self.backend = backend
        self.config = bytearray(256)

    def pointer_kind(self, address):
        if MANAGER + 0x58 <= address < MANAGER + 0xf4 and (address - MANAGER - 0x58) % 8 == 0:
            return "callback"
        if CONFIG <= address < CONFIG + 256:
            relative = address - CONFIG
            if relative % 32 == 24:
                return "function"
            if relative % 32 == 12:
                mode = struct.unpack_from(">I", self.config, relative // 32 * 32)[0]
                if mode == 7:
                    return "callback"
        return None

    def translate(self, address, data, outgoing):
        output = bytearray(data)
        for offset in range(0, len(data), 4):
            kind = self.pointer_kind(address + offset)
            if not kind:
                continue
            mapping = self.backend.callback_map if kind == "callback" else self.backend.function_map
            if not outgoing:
                mapping = {actual: virtual for virtual, actual in mapping.items()}
            word = struct.unpack_from(">I", output, offset)[0]
            struct.pack_into(">I", output, offset, mapping.get(word, word))
        return bytes(output)

    def mem_write(self, address, data):
        if CONFIG <= address and address + len(data) <= CONFIG + 256:
            self.config[address - CONFIG:address - CONFIG + len(data)] = data
        payload = self.translate(address, data, outgoing=True)
        self.backend.process.request(2, address, len(payload), payload=payload)

    def mem_read(self, address, length):
        _, data, _ = self.backend.process.request(1, address, length)
        return self.translate(address, data, outgoing=False)


class NativeBackend:
    def __init__(self, executable, functions, callbacks=()):
        self.process = NativeProcess(executable)
        self.functions = functions
        self.symbols = {name: entry[0] for name, entry in functions.items()}
        self.callbacks = list(callbacks)
        self.callback_map = dict(zip(callbacks, self.process.callback_pointers))
        self.function_map = {self.symbols[name]: self.process.event_pointers[i]
                             for i, name in enumerate(FUNCTION_ORDER[6:]) if name in self.symbols}
        self.cpu = NativeMemory(self)
        self.trace = []

    def call(self, name, *args):
        index = FUNCTION_ORDER.index(name)
        values = list(args)
        if index >= 6:
            if values.pop(0) != MANAGER:
                raise ValueError("Native event tests support the configured manager only")
        if index == 11:
            values[1] = self.callback_map.get(values[1], values[1])
        result, _, self.trace = self.process.request(3, index, args=values)
        kind = self.functions[name][1]
        if kind == "fpr":
            value = struct.unpack("<f", struct.pack("<I", result))[0]
            return struct.unpack(">Q", struct.pack(">d", value))[0]
        return result if kind == "gpr" else None


class NativeRngMachine(NativeBackend):
    def snapshot(self):
        return self.cpu.mem_read(STATE, 624 * 4), self.cpu.mem_read(INDEX, 4)

    def restore(self, snapshot):
        self.cpu.mem_write(STATE, snapshot[0])
        self.cpu.mem_write(INDEX, snapshot[1])


class NativeEventMachine(NativeBackend):
    def write(self, offset, *words):
        self.cpu.mem_write(MANAGER + offset, struct.pack(">" + "I" * len(words), *words))

    def word(self, offset):
        return struct.unpack(">I", self.cpu.mem_read(MANAGER + offset, 4))[0]

    def snapshot(self):
        memory = self.cpu.mem_read(REGION, 0x1000)
        operations = bytearray(self.cpu.mem_read(CONFIG, 256))
        for i in range(8):
            operations[i * 32 + 24:i * 32 + 28] = bytes(4)
        return memory, bytes(operations)
