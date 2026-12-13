"""Small validated GameCube DOL reader shared by local research tools."""
import hashlib
import struct
from pathlib import Path

EXPECTED_SHA1 = "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab"


class Dol:
    def __init__(self, path):
        self.path = Path(path)
        self.data = self.path.read_bytes()
        if len(self.data) < 256:
            raise ValueError("DOL header is truncated")
        self.sha1 = hashlib.sha1(self.data).hexdigest()
        if self.sha1 != EXPECTED_SHA1:
            raise ValueError(f"Wrong DOL: {self.sha1}; expected {EXPECTED_SHA1}")
        words = struct.unpack_from(">64I", self.data)
        self.sections = []
        for i in range(18):
            offset, address, size = words[i], words[18 + i], words[36 + i]
            if not size:
                continue
            if offset < 256 or offset + size > len(self.data):
                raise ValueError(f"Invalid DOL section {i}")
            self.sections.append({"kind": "text" if i < 7 else "data",
                                  "slot": i if i < 7 else i - 7,
                                  "offset": offset, "address": address, "size": size})
        self.bss_address, self.bss_size, self.entry = words[54:57]

    def read(self, address, size):
        for section in self.sections:
            start = section["address"]
            if start <= address and address + size <= start + section["size"]:
                offset = section["offset"] + address - start
                return self.data[offset:offset + size]
        raise ValueError(f"Range {address:#x}+{size:#x} is not in a DOL section")

    def manifest(self):
        return {"sha1": self.sha1, "size": len(self.data), "sections": self.sections,
                "bss_address": self.bss_address, "bss_size": self.bss_size,
                "entry": self.entry}
