"""Execute destination 11 construction/init with texture/input platform boundaries."""
import struct
from pathlib import Path
from ppc_harness import ROOT
from trace_frontend import FrontendTrace, FRONT
from trace_gmf import trace_reader

QUICK = 0x81270000
OBJECT_BYTES = 0x6458
GRID_ADDRESS = 0x800f2368
FUNCTIONS = {"readiness": (0x8001f840, "gpr"), "pack": (0x8001ecd8, None),
             "restore": (0x8001f0c4, None), "cursor": (0x8001fe7c, None),
             "title": (0x8001fb50, None), "process": (0x8001ea6c, "gpr")}


class QuickInitTrace(FrontendTrace):
    def __init__(self, connected=(1, 0, 0, 0)):
        self.connected = connected
        self.fe_labels, self.fe_dimensions, self.connections = [], {}, []
        texture = trace_reader(ROOT / "game/assets/files/GFX/FE/FE.gmf")
        self.fe_textures = {n["label"]: texture["textures"][n["index"]] for n in texture["texture_names"]}
        super().__init__()
        functions = {"quick_ctor": (0x800e2fa0, None), "quick_init": (0x8001dc60, None),
                     "quick_entry": (0x8001d9c4, None), **FUNCTIONS}
        self.machine.functions.update(functions)
        self.machine.symbols.update({n: v[0] for n, v in functions.items()})
        self.cpu.mem_write(QUICK - 16, b"\xa5" * 16 + bytes(OBJECT_BYTES) + b"\x5a" * 16)
        self.machine.call("quick_ctor", QUICK)
        self.machine.call("quick_init", QUICK)
        self.initial_quick = bytes(self.cpu.mem_read(QUICK, OBJECT_BYTES))
        self.initial_frontend = bytes(self.cpu.mem_read(FRONT, 0x600))
        self.check_guards()
        self.grid = list(struct.unpack(">24i", self.dol.read(GRID_ADDRESS, 96)))

    def check_guards(self):
        if bytes(self.cpu.mem_read(QUICK - 16, 16)) != b"\xa5" * 16 or bytes(self.cpu.mem_read(QUICK + OBJECT_BYTES, 16)) != b"\x5a" * 16:
            raise AssertionError("Quick constructor/init exceeded its object")

    def hook(self, cpu, pc, size, user):
        if pc == 0x800b6c24 and self.reg(3) == FRONT + 0x468:
            label = bytes(cpu.mem_read(self.reg(4), 4)).decode("ascii")
            if label in ("HILI", "HIL2"): return super().hook(cpu, pc, size, user)
            if label not in self.fe_textures: raise ValueError(f"Unexpected Quick texture: {label}")
            if label not in self.fe_labels: self.fe_labels.append(label)
            shader = 10 + self.fe_labels.index(label); texture = self.fe_textures[label]
            self.fe_dimensions[shader] = (texture["width"], texture["height"]); self.finish(shader)
        elif pc in (0x800b42a4, 0x800b425c) and self.reg(3) >= 10:
            self.finish(self.fe_dimensions[self.reg(3)][int(pc == 0x800b425c)])
        elif pc == 0x800066c8:
            player = self.reg(4)
            if player >= 4: raise AssertionError("Unexpected Quick initialization pad query")
            self.connections.append(player); self.finish(self.connected[player])
        else:
            super().hook(cpu, pc, size, user)
