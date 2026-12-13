"""type_info getter tests: each guard word (the type_info object's vtable slot) is 0 or built."""


def setup(rng, S):
    return [(a, rng.choice([0, 0, 0x80190000])) for a in (0x80259F4C, 0x80259F54, 0x802592F4, 0x80259300, 0x8025930C, 0x80259318, 0x80259324,
                                                           0x80259330, 0x8025933C, 0x80259348, 0x80259354, 0x80259360, 0x8025936C, 0x80259378, 0x80259384)]
