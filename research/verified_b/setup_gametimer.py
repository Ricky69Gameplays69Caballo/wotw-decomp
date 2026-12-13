"""Game timer tests: MGR = S+0x8000 (pause words +0x2D8AC / +0x2D8B0, +0x2B0, front end +0x518 -> S+0x9000 with
mode byte +0x5BE), round minutes 0x801A5C10 (-1, 0..5) and the frame counter 0x801740E0 one frame before, at and
after the round length (60 frames per unit at 0x800FC960); args are minute counts (-1 included)."""
FPS = 60


def setup(rng, S):
    M = S + 0x8000
    mode = rng.choice([5, 3, 0])
    minutes = rng.choice([0xFFFFFFFF, 1, 3, 0])
    target = FPS * 30 if mode == 5 else (minutes * FPS) & 0xFFFFFFFF
    frames = rng.choice([target - 1, target - 1, target, rng.randrange(1 << 32), 0, 59, 60, 61, 180, 181]) & 0xFFFFFFFF
    return [(0x801A5B44, M), (M + 0x2D8AC, rng.choice([0, 0, 1])), (M + 0x2D8B0, rng.choice([0, 1])),
            (M + 0x2B0, rng.choice([0, 0, 1])), (M + 0x518, S + 0x9000), (S + 0x95BC, mode << 8),
            (0x801A5C10, minutes), (0x801740E0, frames)]


def args(rng):
    return rng.choice([0xFFFFFFFF, 0, 1, 3, 5, 0x7FFFFFFF])
