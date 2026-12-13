"""struct tm at S+0x200 for validate_structure / mktime: sec / min / hour around their ranges (with carries and
negatives), mday from -70 to 400, mon from -30 to 40, year mostly 60..140 with leap-century and out-of-range values."""


def setup(rng, S):
    def pick(lo, hi, extra):
        return rng.choice([rng.randint(lo, hi)] * 4 + extra) & 0xFFFFFFFF
    return [(S + 0x200, pick(0, 59, [60, 61, -1, rng.randint(-200, 400)])), (S + 0x204, pick(0, 59, [60, -1, rng.randint(-200, 400)])),
            (S + 0x208, pick(0, 23, [24, -1, rng.randint(-100, 200)])), (S + 0x20C, pick(1, 31, [0, -1, 29, 30, rng.randint(-70, 400)])),
            (S + 0x210, pick(0, 11, [1, 12, -1, rng.randint(-30, 40)])),
            (S + 0x214, pick(60, 140, [69, 70, 71, 100, 200, 0, -1900 + 2000, rng.randint(-12000, 12000), -10000, 10000, 10001, -10001]))]
