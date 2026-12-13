// Character data loader (0x800AEE90, func_800AEE90): resets the 128 joint slots, parses the file header, then streams the frame
// block, the bone table and the bone data block through the read callback and relocates the stream offsets into pointers.
#include <stdint.h>
extern "C" {

typedef void (*ReadFn)(void *dst, uint32_t len);

void func_800B7B1C(void *slot);                                       // slot constructor
void func_800B2958(uint8_t *chr, ReadFn read, int heap, int32_t *info);   // header parser: info[1] = stream position or -1
void *func_800B9E80(uint32_t size, uint32_t align, int heap);         // heap allocation
void func_800AEA60(uint8_t *chr);                                     // post-load setup
void func_800BBB18(uint8_t *chr, ReadFn read, int heap);              // optional trailing section

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))

struct ChrHeader {
    uint16_t frames;      // +0x0
    uint16_t count;       // +0x2
    uint32_t start;       // +0x4
    uint32_t end;         // +0x8
    uint32_t flags;       // +0xC
};

int func_800AEE90(uint8_t *chr, ReadFn read, int heap) {
    int32_t info[2];
    ChrHeader hdr;
    uint8_t pad[4];
    uint32_t pos;
    uint32_t size;
    uint32_t base;
    uint32_t s1, s2, s3;
    uint8_t *buf;
    uint8_t *slot;
    int k, j;

    H(chr, 0x32) = 0;
    W(chr, 0x38) = 0;
    H(chr, 0x30) = 0;
    W(chr, 0x34) = 0;
    slot = chr + 0x3C;
    for (k = 0x80; k != 0; k--) {
        func_800B7B1C(slot);
        slot += 0x40;
    }
    info[0] = 0;
    H(chr, 0x32) = 0;
    W(chr, 0x2040) = 0;
    info[1] = -1;
    func_800B2958(chr, read, heap, info);
    if (info[1] == -1) return 0;

    pos = info[1] + 0x10;
    read(&hdr, 0x10);
    size = hdr.end - hdr.start;
    H(chr, 0x30) = hdr.frames;
    H(chr, 0x32) = hdr.count;
    pos += size;
    W(chr, 0x34) = (uint32_t)func_800B9E80(size, 0x20, heap);
    read((void *)W(chr, 0x34), size);

    size = H(chr, 0x32) * 16;
    pos += size;
    W(chr, 0x38) = (uint32_t)func_800B9E80(size, 0x20, heap);
    base = pos;
    read((void *)W(chr, 0x38), size);

    s1 = 0;
    for (k = 0; k < H(chr, 0x32); k++) s1 += H(W(chr, 0x38) + 16 * k, 4);
    s2 = 0;
    for (k = 0; k < H(chr, 0x32); k++) s2 += H(W(chr, 0x38) + 16 * k, 2) << 5;
    s3 = 0;
    for (k = 0; k < H(chr, 0x32); k++)
        for (j = 0; j < H(W(chr, 0x38) + 16 * k, 2); j++) s3 += H(chr, 0x30) * 14;
    size = s1 + s2 + s3;
    buf = (uint8_t *)func_800B9E80(size, 0x10, heap);
    pos += size;
    read(buf, size);

    for (k = 0; k < H(chr, 0x32); k++) {
        uint8_t *e = (uint8_t *)W(chr, 0x38) + 16 * k;
        W(e, 8) = (uint32_t)buf + (W(e, 8) - base);
        W(e, 0xC) = (uint32_t)buf + (W(e, 0xC) - base);
        for (j = 0; j < H(e, 2); j++) {
            uint8_t *q = (uint8_t *)W(e, 8) + 32 * j;
            W(q, 0) = (uint32_t)buf + (W(q, 0) - base);
        }
    }

    H(chr, 0x203C) = 0;
    W(chr, 0x2040) = 0;
    func_800AEA60(chr);
    if (hdr.flags & 8) {
        if (pos & 3) read(pad, 4 - (pos & 3));
        func_800BBB18(chr, read, heap);
    }
    return 0;
}
}
