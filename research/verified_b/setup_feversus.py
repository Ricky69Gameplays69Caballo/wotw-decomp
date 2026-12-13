"""Two-player setup screen init tests: screen S+0x100 (vtable +0x1C -> S+0x40000, slot +0x50 -> stub 0x800AE250;
cursor widgets +0x2088 / +0x2344 with vtable +0x70 -> S+0x40100 (slot +0x20 -> stub 0x800B269C); preview widgets
+0x1200 / +0x1940 with vtable +0x70 -> S+0x40200 (slot +0x20 -> stub 0x800B26C4)); MGR = S+0x48000 with front end
S+0x49000; settings word 0x801A5BF0 0 / 1."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    s = S + 0x100
    adj = lambda: rng.choice([0, 4, 0xFFFC]) << 16
    p = [(s + 0x1C, S + 0x40000), (S + 0x40050, adj()), (S + 0x40054, 0x800AE250),
         (S + 0x40120, adj()), (S + 0x40124, 0x800B269C), (S + 0x40220, adj()), (S + 0x40224, 0x800B26C4),
         (0x801A5B44, S + 0x48000), (S + 0x48518, S + 0x49000), (0x801A5BF0, rng.choice([0, 1]))]
    for k in range(2):
        p += [(s + 0x2088 + k * 0x2BC + 0x70, S + 0x40100), (s + 0x1200 + k * 0x740 + 0x70, S + 0x40200),
              (s + 0x1240 + k * 0x740, f32(rng.uniform(-300, 300))), (s + 0x60 + k * 0x8F0, f32(rng.uniform(-300, 300)))]
    return p
