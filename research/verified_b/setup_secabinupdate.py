"""Cabin update tests (0x8006B1E8): event at S+0x100 (vtable W(+0) -> S+0x3000 with this-adjust +0x18 and the
1-argument test stub at +0x1C; flood state +0x1C14 in 0..4 with its timer +0x2E8 at the phase edges, length +0x2EC,
drain mark +0x2F0; opening tick +0x312 around 8; effects +0x310 / +0x311; anim list +0xB78 count 0..2 -> S+0x3200;
crate flags and the dropped-crate count +0x1D8; model bytes +0x1D9.. ; waterline +0x1C08); MGR = S+0x8000 with the
reset flag +0x2D89C, sound block W(+0x2D888) -> S+0x3100 (per-player flags +0x88), player count and active flags."""
import struct

NONE = 0xC7


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    st = rng.choice([0, 0, 1, 2, 2, 3, 3, 4])
    length = rng.choice([200, 400])
    t = {0: rng.choice([length - 180, length - 1, 5, 0x40]), 1: 3, 2: rng.choice([0xEF, 0x20, 0x40, 0x41, 0]),
         3: rng.choice([1, 0x31, 1, 7]), 4: 1}[st]
    m = lambda: rng.randrange(8)
    p = [(0x801A5B44, M), (C, S + 0x3000), (S + 0x3018, rng.choice([0, 8]) << 16), (S + 0x301C, 0x80003108),
         (C + 0x1C14, st << 24), (C + 0x2E8, t), (C + 0x2EC, length), (C + 0x2F0, 0x30),
         (C + 0x310, (rng.choice([NONE, 2]) << 24) | (rng.choice([NONE, 4]) << 16) | (rng.choice([3, 7, 8, 9, 9]) << 8)),
         (C + 0xB78, rng.randrange(3)), (C + 0xB80, S + 0x3200),
         (C + 0x1D8, (rng.randrange(10) << 24) | (m() << 16) | (m() << 8)), (C + 0x1DC, (m() << 16) | (m() << 8) | m()),
         (C + 0x1E0, (m() << 24) | (m() << 16)),
         (M + 0x2D89C, rng.choice([0, 0, 1])), (M + 0x2D888, S + 0x3100), (M + 0x2D874, rng.randrange(5) << 24)]
    for k in range(2):
        start = rng.randrange(5)
        p += [(S + 0x3204 + 0x20 * k, start), (S + 0x3208 + 0x20 * k, start + rng.randrange(1, 4)),
              (C + 0xB8C + 4 * k, start + rng.randrange(4))]
    for i in range(10):
        e = C + i * 0x24
        p += [(e + 0x20, rng.choice([0, 1])), (e + 8, f32(rng.uniform(-50, 50))), (e + 0xC, f32(rng.uniform(-50, 50))),
              (e + 0x10, f32(rng.uniform(-50, 50)))]
    for j in range(3):
        p.append((C + 0x1C08 + 4 * j, f32(rng.uniform(-50, 50))))
    for q in range(4):
        p += [(M + q * 0xB400 + 0xB8A8, rng.choice([0, 1, 1])), (S + 0x3188 + 4 * q, rng.choice([0, 1, 1]))]
    return p
