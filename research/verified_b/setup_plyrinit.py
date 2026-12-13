"""CPlayer::Initialise tests: player S+0x10000 (random state flags +0xB3E0), MGR = S+0x40000 with level setup +0x518 ->
S+0x41000 (per-player shade +0x564.., name ids +0x571.. / +0x574.., level id +0x5BD in 0..12)."""


def setup(rng, S):
    M, L = S + 0x40000, S + 0x41000
    out = [(0x801A5B44, M), (M + 0x518, L), (M + 0x2D894, rng.getrandbits(32)), (S + 0x10000 + 0xB3E0, rng.getrandbits(32))]
    raw = bytearray(rng.randrange(256) for _ in range(0x60))
    for i in range(0, 0x5C, 4):
        out.append((L + 0x564 + i, int.from_bytes(raw[i:i + 4], "big")))
    out.append((L + 0x5BC, (raw[0x5C] << 24) | (rng.randrange(13) << 16) | (raw[0x5D] << 8) | raw[0x5E]))
    return out
