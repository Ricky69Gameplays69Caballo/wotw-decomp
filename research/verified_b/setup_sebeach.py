"""Beach event logic tests (0x80067E00 / 0x80067E98 / 0x80068050): event object at S+0x100 (state 0..3, wave timer
around 45 / 69, surface height, effect bytes, pickup states, pickups placed near the object or far away), an object
at S+0x2000 (player number, radius / height +4, position +8 in and around the wave box x 39..159, z 68..200), the
offset vector at S+0x2100; MGR = S+0x8000."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, O = S + 0x100, S + 0x2000
    pos = [rng.uniform(30, 170), rng.uniform(-40, 30), rng.uniform(60, 210)]
    p = [(0x801A5B44, S + 0x8000), (C + 0x4668, rng.choice([0, 1, 2, 2, 3]) << 24),
         (C + 0x3F28, rng.choice([0, 30, 45, 46, 60, 69, 70])), (C + 0x4664, f32(rng.uniform(-20, 20))),
         (C + 0x45E0, (rng.choice([0xC7, 4]) << 24) | (rng.choice([0xC7, 6]) << 16)),
         (O, rng.randrange(1, 5) << 24), (O + 4, f32(rng.uniform(0, 30)))]
    for i in range(3):
        p.append((O + 8 + 4 * i, f32(pos[i])))
        p.append((S + 0x2100 + 4 * i, f32(rng.uniform(-5, 5))))
    for k in range(2):
        m = C + k * 0xBFC
        p.append((m + 0x3280, rng.choice([0, 1, 1, 2, 3]) << 24))
        near = rng.random() < 0.6
        for o, i in ((0x3264, 0), (0x3284, 1), (0x326C, 2)):
            p.append((m + o, f32(pos[i] + (rng.uniform(-15, 15) if near else rng.uniform(100, 300)))))
    return p
