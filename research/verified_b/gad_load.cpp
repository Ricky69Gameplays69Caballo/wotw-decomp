// GAD (magic 'GAD\3') file loader (0x800AE274, func_800AE274): reads the header and data block through a caller-supplied read
// function, relocates the entry tables and builds a 0x120-byte runtime object for every entry flagged -1.
#include <stdint.h>
extern "C" {

typedef void (*ReadFn)(void *dst, uint32_t len);

void func_8008A9B4(const char *fmt, ...);                         // OSReport-style warning
void *func_80082874(void *dst, int c, uint32_t n);                // memset
void *func_800B9E80(uint32_t size, uint32_t align, int heap);     // heap allocation

struct GADHeader {
    uint32_t magic;
    uint32_t numEntries;
    uint32_t numExtra;
    uint32_t dataSize;
};

struct GADSet {
    uint32_t numEntries;   // +0x00
    uint32_t numExtra;     // +0x04
    uint8_t *data;         // +0x08
    uint8_t *entries;      // +0x0C
    uint8_t *extra;        // +0x10
};

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define F(p, off) (*(float *)((uint8_t *)(p) + (off)))
#define ENTRY(set, i) ((set)->entries + (i) * 32)

void func_800AE274(GADSet *set, ReadFn read, int heap) {
    GADHeader hdr;
    uint8_t *data;
    uint32_t i;

    read(&hdr, 16);
    if (hdr.magic != 0x47414403) {
        func_8008A9B4((const char *)0x800F78A8u, hdr.magic, 0x47414403);
        if (set) func_80082874(set, 0, 0x14);
        return;
    }
    data = (uint8_t *)func_800B9E80(hdr.dataSize, 16, heap);
    if (!data) return;
    read(data, hdr.dataSize);

    set->numEntries = hdr.numEntries;
    set->numExtra = hdr.numExtra;
    set->data = data;
    set->entries = data;
    set->extra = set->data + hdr.numEntries * 32;

    for (i = 0; i < set->numEntries; i++) {
        if ((int32_t)W(ENTRY(set, i), 4) == -1) {
            uint8_t *src = data + W(ENTRY(set, i), 0x1C);
            uint8_t *obj;
            int k;
            uint32_t a, b, c, m;

            if (W(src, 0x10)) W(src, 0xC) += (uint32_t)src;
            for (k = 0; k < 3; k++) {
                W(src, 0x14 + 8 * k) = W(src, 0x18 + 8 * k) ? (uint32_t)src + W(src, 0x14 + 8 * k) : 0;
                W(src, 0x2C + 8 * k) = W(src, 0x30 + 8 * k) ? (uint32_t)src + W(src, 0x2C + 8 * k) : 0;
            }

            W(ENTRY(set, i), 0x1C) = (uint32_t)func_800B9E80(0x120, 16, heap);
            obj = (uint8_t *)W(ENTRY(set, i), 0x1C);
            if (!obj) return;

            W(obj, 0) = W(src, 4);
            W(obj, 4) = W(src, 0);
            W(obj, 0xF0) = (uint32_t)(src + 0x60);
            W(obj, 8) = W(src, 8);
            W(obj, 0xC) = 0;
            W(obj, 0x10) = W(ENTRY(set, i), 0);
            W(obj, 0x14) = 0;
            W(obj, 0x2C) = 1;
            W(obj, 0x18) = W(src, 0x10);
            W(obj, 0x1C) = 0;
            for (k = 0; k < 3; k++) {
                W(obj, 0x20 + 4 * k) = 0;
                W(obj, 0x30 + 4 * k) = 0;
                W(obj, 0x3C + 4 * k) = (uint32_t)(src + 0x14 + 8 * k);
                W(obj, 0x4C + 4 * k) = (uint32_t)(src + 0x2C + 8 * k);
            }
            W(obj, 0xF4) = 0;
            W(obj, 0x48) = W(src, 0xC);
            W(obj, 0xF8) = 0;
            W(obj, 0xFC) = 0;
            F(obj, 0x6C) = *(float *)0x800F78F0u;
            F(obj, 0x60) = F(src, 0x44);
            F(obj, 0x64) = F(src, 0x48);
            F(obj, 0x68) = F(src, 0x4C);

            W(obj, 0x5C) = W(ENTRY(set, i), 8) ? W(ENTRY(set, W(ENTRY(set, i), 0xC)), 0x1C) : 0;

            a = W(obj, 0);
            b = W(obj, 4);
            c = W(obj, 8);
            if (a > b) {
                if (a > c) m = a;
                else if (b >= c) m = b;
                else m = c;
            } else {
                m = c < b ? b : c;
            }
            W(obj, 0x58) = m;

            F(obj, 0x10C) = *(float *)0x800F78F0u;
            F(obj, 0x100) = F(src, 0x50);
            F(obj, 0x104) = F(src, 0x54);
            F(obj, 0x108) = F(src, 0x58);
            F(obj, 0x110) = F(ENTRY(set, i), 0x10);
            F(obj, 0x114) = F(ENTRY(set, i), 0x14);
            F(obj, 0x118) = F(ENTRY(set, i), 0x18);
        } else {
            W(set->data + i * 32, 0x1C) += (uint32_t)data;
        }
    }
    for (i = 0; i < set->numExtra; i++) W(set->extra + i * 32, 0x1C) += (uint32_t)data;
}
}
