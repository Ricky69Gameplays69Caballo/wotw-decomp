"""Vertex animation tests: scene at S+0x100 (model count +0, model table +8 -> S+0x20000 with header S+0x4000 whose
+0x28 is the vertices per frame), animation at S+0x200 (model, first frame, frame count, data +0x1C -> S+0x8000);
the frame argument runs around the animation's range."""


def setup(rng, S):
    return [(S + 0x100, rng.randrange(1, 8)), (S + 0x108, S + 0x20000), (S + 0x4028, rng.randrange(1, 6)),
            (S + 0x200, rng.randrange(9)), (S + 0x204, rng.randrange(5)), (S + 0x20C, rng.randrange(4)),
            (S + 0x21C, S + 0x8000)] + [(S + 0x20000 + i * 0x9C, S + 0x4000) for i in range(8)]
