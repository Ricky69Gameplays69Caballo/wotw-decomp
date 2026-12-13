"""qsort tests: an int comparator in PPC code at S+0x20 (returns *a - *b on the first word), and an array at S+0x1000 of
n elements of the element size chosen by the test (keys drawn from a small range so duplicates occur; remaining words are
unique payloads that expose the exact element order); also an unaligned copy at S+0x3001 for the byte-swap path."""
import struct


def setup(rng, S):
    code = [0x80630000, 0x80840000, 0x7C641850, 0x4E800020]   # lwz r3,0(r3); lwz r4,0(r4); subf r3,r4,r3; blr
    p = [(S + 0x20 + 4 * i, w) for i, w in enumerate(code)]
    words = []
    kr = rng.choice([3, 10, 1000])
    for i in range(0x400):
        words.append(rng.randrange(kr) if i % 4 == 0 else (i * 2654435761) & 0xFFFFFFFF)
    if rng.random() < 0.2: words = [w if i % 4 else i // 4 for i, w in enumerate(words)]        # already sorted
    if rng.random() < 0.2: words = [w if i % 4 else 0x400 - i // 4 for i, w in enumerate(words)]   # reversed
    p += [(S + 0x1000 + 4 * i, w) for i, w in enumerate(words)]
    return p
