"""Execute original font initialization and capture text quads before GPU submission."""
import struct

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_PC
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine

FONT, GLOBAL, STRING = 0x81200000, 0x81210000, 0x81220000
DEFINITION, COLOR, ARGUMENT = 0x81221000, 0x81221100, 0x81222000
PRIMARY, ACCENTS, CTYPE = 0x800fc5f8, 0x800fc864, 0x800f6ca1
LABELS = ["FONT", "FONG", "BUTT", "BUTX", "BUTS", "BUTC", "INFI", "DPAD"]


def float_bits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


class FontTrace:
    def __init__(self, dol=None):
        self.dol = dol or Dol(ROOT / "baserom.dol")
        self.machine = PowerPCMachine(self.dol, {"init": (0x8000ab50, None),
                                                "sprite_constructor": (0x8001009c, None),
                                                "draw": (0x8000afb4, None),
                                                "formatted": (0x8000b91c, None),
                                                "screen_width": (0x800b6a90, "gpr"),
                                                "screen_height": (0x800b6a98, "gpr"),
                                                "measure": (0x8000bc6c, "fpr")})
        self.cpu = self.machine.cpu
        self.cpu.mem_write(0x801a5b44, struct.pack(">I", GLOBAL))
        self.cpu.mem_write(GLOBAL + 0x514, struct.pack(">I", FONT))
        # Isolated original libc context for vsprintf and strtok. No formatting
        # or tokenization boundary is replaced by Python.
        self.cpu.mem_write(0x802594cc, struct.pack(">I", GLOBAL + 0x1000))
        self.cpu.mem_write(FONT - 32, b"\xa5" * 32)
        self.cpu.mem_write(FONT + 0x3000, b"\x5a" * 32)
        self.quads, self.lookups = [], []
        self.cpu.hook_add(UC_HOOK_CODE, self.hook)
        # Startup constructs both six-sprite arrays at 0x8002939c/0x800293bc.
        for base in (0x1b54, 0x2e84):
            for i in range(6):
                self.machine.call("sprite_constructor", FONT + base + i * 0x2c)
        self.machine.call("init", FONT)
        if bytes(self.cpu.mem_read(FONT - 32, 32)) != b"\xa5" * 32 or bytes(self.cpu.mem_read(FONT + 0x3000, 32)) != b"\x5a" * 32:
            raise AssertionError("Original font initialization exceeded the bounded object")
        self.initial_font = bytes(self.cpu.mem_read(FONT, 0x3000))
        self.screen = [self.machine.call("screen_width"), self.machine.call("screen_height")]

    def reg(self, number):
        return self.cpu.reg_read(UC_PPC_REG_3 + number - 3)

    def fpr(self, number):
        return struct.unpack(">d", struct.pack(">Q", self.cpu.reg_read(UC_PPC_REG_FPR1 + number - 1)))[0]

    def finish(self, value=0):
        self.cpu.reg_write(UC_PPC_REG_3, value)
        self.cpu.reg_write(UC_PPC_REG_PC, self.cpu.reg_read(UC_PPC_REG_LR))

    def hook(self, cpu, address, size, user):
        if address == 0x8000b91c:
            cpu.reg_write(UC_PPC_REG_13, 0x802613a0)
        elif address == 0x800b6c24: # Shader lookup boundary; CPU font setup stays original.
            label = bytes(cpu.mem_read(self.reg(4), 4)).decode("ascii")
            if label not in LABELS or self.reg(3) != GLOBAL + 0x90:
                raise ValueError(f"Unexpected original font shader lookup: {label}")
            self.lookups.append(label)
            self.finish(LABELS.index(label))
        elif address in (0x800b42a4, 0x800b425c): # Texture dimensions for original sprite setup.
            label = LABELS[self.reg(3)]
            dimension = 256 if label in ("FONT", "FONG") else 64 if label == "DPAD" else 32
            self.finish(dimension)
        elif address == 0x800b42ec: # Capture the actual original quad before graphics submission.
            glyph = bytes(cpu.mem_read(self.reg(3), 16))
            self.quads.append({"shader": struct.unpack_from(">H", glyph, 4)[0],
                               "rect": list(struct.unpack_from(">4H", glyph, 6)),
                               "interface": False,
                               "color": list(struct.unpack(">4I", cpu.mem_read(self.reg(4), 16))),
                               "xy_bits": [float_bits(self.fpr(i)) for i in range(1, 5)]})
            self.finish()
        elif address == 0x800b44ec:
            shader = self.reg(4)
            dimension = 64 if LABELS[shader] == "DPAD" else 32
            self.quads.append({"shader": shader, "rect": [0, 0, dimension, dimension],
                               "interface": True,
                               "color": list(struct.unpack(">4I", cpu.mem_read(self.reg(5), 16))),
                               "xy_bits": [float_bits(self.fpr(i)) for i in range(1, 5)]})
            self.finish()

    def info(self):
        memory = self.initial_font
        def records(offset, count):
            return [list(struct.unpack_from(">4H", memory, offset + i * 16 + 6)) for i in range(count)]
        def parameters(offset):
            height, space, spacing = struct.unpack_from(">HHh", memory, offset)
            return {"height": height, "space": space, "spacing": spacing,
                    "scale_bits": struct.unpack_from(">I", memory, offset + 8)[0]}
        if records(0x1c5c, 124) != records(0x10, 124) or memory[0x245c:0x255c] != memory[0x810:0x910] or parameters(0x255c) != parameters(0x910):
            raise AssertionError("Original FONT/FONG styles do not share expected glyph metrics")
        return {"primary": records(0x10, 124), "accents": records(0x2578, 50),
                "lookup": list(memory[0x810:0x910]), "accent_lookup": list(memory[0x2d78:0x2e78]),
                "parameters": parameters(0x910), "accent_parameters": parameters(0x2e78),
                "screen": self.screen,
                "default_color": list(struct.unpack(">4I", self.dol.read(0x800f0cfc, 16))),
                "icons": [{"shader": struct.unpack_from(">I", memory, 0x2e84 + i * 0x2c + 4)[0],
                           "width": 64 if i == 5 else 32, "height": 64 if i == 5 else 32} for i in range(6)],
                "shader_lookups": self.lookups}

    def execute(self, text, alternate=False, x=0.0, y=0.0, height=30.0, color=None):
        if b"\0" in text or len(text) > 240:
            raise ValueError("Invalid text trace length")
        self.cpu.mem_write(FONT, self.initial_font)
        self.cpu.mem_write(STRING, text + b"\0\0")
        if color is not None:
            self.cpu.mem_write(COLOR, struct.pack(">4I", *color))
        for i, value in enumerate((x, y, height)):
            self.cpu.reg_write(UC_PPC_REG_FPR1 + i, struct.unpack(">Q", struct.pack(">d", value))[0])
        self.quads = []
        self.machine.call("draw", FONT + (0x1c5c if alternate else 0x10), STRING, COLOR if color is not None else 0)
        quads = self.quads.copy()
        self.cpu.reg_write(UC_PPC_REG_FPR1, struct.unpack(">Q", struct.pack(">d", height))[0])
        self.machine.call("measure", FONT + (0x1c5c if alternate else 0x10), STRING)
        return {"quads": quads, "width_bits": float_bits(self.fpr(1))}

    def formatted(self, text, alternate=False, x=0.0, y=0.0, height=30.0, flags=0, color=None):
        if b"\0" in text or len(text) > 240:
            raise ValueError("Invalid formatted trace input")
        self.cpu.mem_write(FONT, self.initial_font)
        self.cpu.mem_write(STRING, b"%s\0")
        self.cpu.mem_write(ARGUMENT, text + b"\0")
        if color is not None:
            self.cpu.mem_write(COLOR, struct.pack(">4I", *color))
        self.cpu.mem_write(DEFINITION, struct.pack(">IfIH", FONT + (0x1c5c if alternate else 0x10),
                                                  height, COLOR if color is not None else 0, flags))
        self.cpu.mem_write(GLOBAL + 0x1000, bytes(0x100))
        for i, value in enumerate((x, y)):
            self.cpu.reg_write(UC_PPC_REG_FPR1 + i, struct.unpack(">Q", struct.pack(">d", value))[0])
        self.quads = []
        self.machine.call("formatted", DEFINITION, STRING, ARGUMENT)
        return {"quads": self.quads.copy()}


def metrics_bytes(trace):
    info = trace.info()
    def parameters(p):
        return struct.pack(">IIiI", p["height"], p["space"], p["spacing"], p["scale_bits"])
    payload = (parameters(info["parameters"]) + parameters(info["accent_parameters"]) +
               trace.dol.read(PRIMARY, 124 * 5) + trace.dol.read(ACCENTS, 50 * 5) + trace.dol.read(CTYPE, 256))
    payload += struct.pack(">6I", *info["screen"], *info["default_color"])
    payload += b"".join(struct.pack(">IHH", i["shader"], i["width"], i["height"]) for i in info["icons"])
    return b"WFM2" + struct.pack(">3I", len(payload) + 16, 124, 50) + payload
