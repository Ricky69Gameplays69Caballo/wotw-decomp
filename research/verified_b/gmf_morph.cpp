// Morph-target section loader (0x800BBB18, func_800BBB18): optional 'MFGC' block after a GMF model. For each listed
// material-texture record (object index, record index) it allocates the target table and, per target, the packed delta
// positions (6 bytes per vertex) and their vertex indices.
#include <stdint.h>
extern "C" {

typedef void (*ReadFn)(void *dst, uint32_t len);

void *func_800B9E80(uint32_t size, uint32_t align, int heap);      // heap allocation

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))

void func_800BBB18(uint8_t *chr, ReadFn read, int heap) {
    uint8_t L[0x18] __attribute__((aligned(4)));         // L[x] mirrors r1 + x
    uint32_t i;

    read(L + 0x10, 4);
    if (W(L, 0x10) != 0x4D464743) return;                // 'MFGC'
    read(L + 0x14, 4);
    for (i = 0; i < W(L, 0x14); i++) {
        uint8_t *rec;
        uint16_t n, k;

        read(L + 8, 2);
        read(L + 0xA, 2);
        read(L + 0xC, 2);
        rec = (uint8_t *)W(W(chr, 0x14) + H(L, 8) * 0x34, 0x20) + H(L, 0xA) * 0x18;
        n = H(L, 0xC);
        H(rec, 0xE) = n;
        W(rec, 0x10) = n ? (uint32_t)func_800B9E80(n * 12, 0x10, heap) : 0;
        for (k = 0; k < H(L, 0xC); k++) {
            uint8_t *t;
            uint16_t cnt;
            read(L + 0xE, 2);
            cnt = H(L, 0xE);
            t = (uint8_t *)W(rec, 0x10) + k * 12;
            if (cnt) {
                H(W(rec, 0x10), k * 12) = cnt;
                W(t, 4) = (uint32_t)func_800B9E80(cnt * 6, 0x10, heap);
                W(t, 8) = (uint32_t)func_800B9E80(H(L, 0xE) << 1, 0x10, heap);
                read((void *)W(t, 4), H(L, 0xE) * 6);
                read((void *)W(t, 8), H(L, 0xE) << 1);
            } else {
                W(t, 4) = 0;
                W(t, 8) = 0;
            }
        }
    }
}
}
