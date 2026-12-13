"""Original localization and frontend label CPU paths, with graphics boundaries captured."""
import struct

from trace_fonts import FontTrace, FONT, GLOBAL, float_bits
from unicorn.ppc_const import UC_PPC_REG_13

TABLE, LANGUAGE, SAVE_LANGUAGE = 0x8010d139, 0x8010d138, 0x801a5c04
MODE, LABEL, FRONT = 0x81230000, 0x81232000, 0x81240000
FUNCTIONS = {"text_get": (0x8000ffd4, "gpr"), "text_change": (0x80010040, None),
             "text_valid": (0x80010054, "gpr"), "text_language": (0x8001006c, "gpr"),
             "text_english": (0x80010078, None), "label_ctor": (0x80010784, None),
             "label_render": (0x8001085c, None), "mode_ctor": (0x80016ba8, None),
             "mode_init": (0x80016de8, None), "mode_labels": (0x80014408, "gpr"),
             "footer_render": (0x80011464, None)}


def label_bytes(spec):
    state = sum(int(spec.get(key, False)) * bit for key, bit in
                [("visible", 1), ("selected", 2), ("animated", 4), ("override_color", 8), ("pulse", 16)])
    return struct.pack(">HBBHH8I", spec["id"], spec["suffix"], int(spec.get("alternate", False)), spec["flags"], state,
                       *spec["xy_bits"], spec["height_bits"], spec["scale_bits"], *spec["color"])


class FrontendTrace(FontTrace):
    def __init__(self):
        self.decorations = []
        self.draws = []
        super().__init__()
        self.machine.functions.update(FUNCTIONS)
        self.machine.symbols.update({name: value[0] for name, value in FUNCTIONS.items()})
        self.cpu.mem_write(GLOBAL + 0x518, struct.pack(">I", FRONT))
        self.cpu.mem_write(LABEL - 32, b"\xa5" * 32)
        self.cpu.mem_write(LABEL + 0x8c, b"\x5a" * 32)
        self.machine.call("label_ctor", LABEL)
        if bytes(self.cpu.mem_read(LABEL - 32, 32)) != b"\xa5" * 32 or bytes(self.cpu.mem_read(LABEL + 0x8c, 32)) != b"\x5a" * 32:
            raise AssertionError("Original label constructor exceeded its object")
        self.initial_label = bytes(self.cpu.mem_read(LABEL, 0x8c))
        self.machine.call("mode_ctor", MODE)
        self.machine.call("mode_init", MODE)
        self.initial_mode = bytes(self.cpu.mem_read(MODE, 0x59c))
        # Follow the actual append links, including the footer pair, rather
        # than inferring visibility from initialized but disconnected labels.
        node = struct.unpack(">I", self.cpu.mem_read(MODE + 0x10, 4))[0]
        chain = []
        while node:
            if node in chain or len(chain) >= 8:
                raise AssertionError("Unexpected original mode control chain")
            chain.append(node)
            node = struct.unpack(">I", self.cpu.mem_read(node + 0x68, 4))[0]
        self.mode_chain = [node - MODE for node in chain]
        if self.mode_chain != [0x20, 0xb0, 0x140, 0x380, 0x410]:
            raise AssertionError("Original initial mode control chain changed")
        if struct.unpack_from(">4I", self.initial_mode) != (MODE + 0x20, 0, 0, 0) or struct.unpack_from(">I", self.initial_mode, 0x18)[0]:
            raise AssertionError("Original initial mode uses an unexpected selection policy")
        for i, offset in enumerate(self.mode_chain):
            flags = struct.unpack_from(">4I", self.initial_mode, offset + 0x44)
            if flags != (1, int(i < 4), int(i == 0), 0):
                raise AssertionError("Original initial control visibility/enabled/selected/blocked flags changed")
        self.phase = {a: bytes(self.cpu.mem_read(a, n)) for a, n in [(0x801736d0, 4), (0x801736d4, 4),
                                                                 (0x801736d8, 3)]}

    def hook(self, cpu, address, size, user):
        if address == 0x8001085c:
            cpu.reg_write(UC_PPC_REG_13, 0x802613a0)
        if address == 0x800b6c24 and self.reg(3) == FRONT + 0x468:
            label = bytes(cpu.mem_read(self.reg(4), 4)).decode("ascii")
            if label not in ("HILI", "HIL2"):
                raise ValueError(f"Unexpected frontend decoration: {label}")
            self.finish(8 if label == "HILI" else 9)
        elif address in (0x800b42a4, 0x800b425c) and self.reg(3) >= 8:
            if self.reg(3) not in (8, 9):
                raise ValueError("Unexpected frontend texture ID")
            self.finish(32 if address == 0x800b425c else 128)
        elif address == 0x800b44ec and self.reg(4) >= 8:
            self.decorations.append({"shader": self.reg(4), "rect": [0, 0, 128, 32], "interface": True,
                                     "color": list(struct.unpack(">4I", cpu.mem_read(self.reg(5), 16))),
                                     "xy_bits": [float_bits(self.fpr(i)) for i in range(1, 5)]})
            self.draws.append(self.decorations[-1])
            self.finish()
        else:
            before = len(self.quads)
            super().hook(cpu, address, size, user)
            self.draws.extend(self.quads[before:])

    def change_language(self, language):
        self.machine.call("text_change", language)
        return {"current": self.machine.call("text_language"), "valid": bool(self.machine.call("text_valid")),
                "save": bytes(self.cpu.mem_read(SAVE_LANGUAGE, 1))[0]}

    def string(self, index):
        pointer = self.machine.call("text_get", index)
        raw = bytes(self.cpu.mem_read(pointer, 255))
        if b"\0" not in raw:
            raise ValueError("Original text record has no terminator")
        return pointer, raw.split(b"\0", 1)[0]

    def defaults(self):
        return self.read_label(self.initial_label)

    @staticmethod
    def read_label(memory):
        return {"xy_bits": list(struct.unpack_from(">2I", memory, 0x3c)),
                "visible": bool(struct.unpack_from(">I", memory, 0x44)[0]),
                "selected": bool(struct.unpack_from(">I", memory, 0x4c)[0]),
                "override_color": bool(struct.unpack_from(">I", memory, 0x50)[0]),
                "color": list(struct.unpack_from(">4I", memory, 0x58)),
                "height_bits": struct.unpack_from(">I", memory, 0x74)[0],
                "scale_bits": struct.unpack_from(">I", memory, 0x78)[0],
                "flags": struct.unpack_from(">H", memory, 0x7c)[0],
                "animated": bool(struct.unpack_from(">I", memory, 0x84)[0]),
                "id": struct.unpack_from(">H", memory, 0x88)[0], "suffix": memory[0x8a]}

    def mode_records(self):
        return [self.read_label(self.initial_mode[0x20 + i * 0x90:0xac + i * 0x90]) for i in range(7)]

    def footer_records(self):
        return [self.read_label(self.initial_mode[o:o + 0x8c]) for o in (0x484, 0x510)]

    def animation_bytes(self):
        return (bytes(self.cpu.mem_read(0x801736d0, 8)) + bytes(self.cpu.mem_read(0x801736d8, 3)) +
                bytes([bool(struct.unpack(">I", self.cpu.mem_read(0x801a5bfc, 4))[0])]))

    def set_animation(self, state):
        self.cpu.mem_write(0x801736d0, state[:8])
        self.cpu.mem_write(0x801736d8, state[8:11])
        self.cpu.mem_write(0x801a5bfc, struct.pack(">I", state[11]))

    def label(self, spec, language=0, animation=None):
        self.cpu.mem_write(FONT, self.initial_font)
        self.cpu.mem_write(GLOBAL + 0x1000, bytes(0x100))
        self.cpu.mem_write(LABEL, self.initial_label)
        for a, data in self.phase.items():
            self.cpu.mem_write(a, data)
        self.cpu.mem_write(0x801a5bfc, bytes(4))
        if animation is not None:
            self.set_animation(animation)
        self.change_language(language)
        m = bytearray(self.initial_label)
        struct.pack_into(">2I", m, 0x3c, *spec["xy_bits"])
        for offset, key in [(0x44, "visible"), (0x4c, "selected"), (0x50, "override_color"), (0x84, "animated")]:
            struct.pack_into(">I", m, offset, int(spec[key]))
        struct.pack_into(">I", m, 0x54, int(spec.get("pulse", False)))
        struct.pack_into(">4I", m, 0x58, *spec["color"])
        struct.pack_into(">2I", m, 0x74, spec["height_bits"], spec["scale_bits"])
        struct.pack_into(">H", m, 0x7c, spec["flags"])
        struct.pack_into(">H", m, 0x88, spec["id"])
        m[0x8a] = spec["suffix"]
        struct.pack_into(">I", m, 0x80, FONT + (0x2568 if spec.get("alternate") else 0x91c))
        self.cpu.mem_write(LABEL, bytes(m))
        self.quads, self.decorations, self.draws = [], [], []
        self.machine.call("label_render", LABEL)
        return {"quads": self.quads.copy(), "scale_bits": struct.unpack(">I", self.cpu.mem_read(LABEL + 0x78, 4))[0]}

    def render_label(self, spec, language=0, animation=None):
        result = self.label(spec, language, animation)
        return {**result, "quads": self.draws.copy(), "animation_hex": self.animation_bytes().hex()}

    def mode_frame(self, selected=0, language=0, reset=False, alternate=False):
        if reset:
            self.cpu.mem_write(FONT, self.initial_font)
            self.cpu.mem_write(MODE, self.initial_mode)
            for a, data in self.phase.items():
                self.cpu.mem_write(a, data)
            self.cpu.mem_write(0x801a5bfc, struct.pack(">I", int(alternate)))
        self.change_language(language)
        self.quads, self.decorations, self.draws = [], [], []
        for i, record in enumerate((0, 1, 2, 6)):
            pointer = MODE + 0x20 + record * 0x90
            self.cpu.mem_write(pointer + 0x4c, struct.pack(">I", int(selected == i)))
            self.machine.call("label_render", pointer)
        self.machine.call("footer_render", MODE + 0x410)
        return self.draws.copy()


def frontend_bytes(trace):
    # Game-derived data stays in the ignored asset root.
    data = trace.dol.read(TABLE, 6 * 274 * 255)
    constants = trace.dol.read(0x800f1330, 8) + trace.dol.read(0x800f134c, 4) + trace.dol.read(0x800f1310, 16)
    records = []
    for spec in trace.mode_records():
        records.append(struct.pack(">HH4I", spec["id"], spec["flags"], *spec["xy_bits"], spec["height_bits"], spec["scale_bits"]))
    decoration = trace.dol.read(0x800f1348, 32)
    phase = b"".join(trace.phase[a] for a in (0x801736d0, 0x801736d4, 0x801736d8)) + b"\0"
    dimensions = struct.pack(">4H", 128, 32, 128, 32)
    footers = b"".join(label_bytes(spec) for spec in trace.footer_records())
    payload = constants + b"".join(records) + decoration + phase + dimensions + footers + data
    return b"WFT2" + struct.pack(">4I", 20 + len(payload), 6, 274, 255) + payload
