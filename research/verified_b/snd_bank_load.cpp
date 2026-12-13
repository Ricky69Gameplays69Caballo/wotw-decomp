// Sound bank sample data (both need sound up, small-data 0x80259730). 0x800C2594 attaches a bank's samples: makes
// the header's sample-table offset (+4) a pointer (+0x38), derives the sample file name by replacing the extension
// with "gck", and when the bank has sample data (+0x24 bytes) reserves its ARAM space (0x800C2DE8 into +0x2C),
// counts it (0x8025BDA8) and starts loading the file into it (0x800C29DC). 0x800C2694 releases a loaded bank (+0):
// queues its ARAM block (+0x2C..+0x34) on the free list (0x80204C9C, 12-byte entries, count 0x80259788; the entry's
// first word ends up as 1) sorted with 0x800C880C / 0x800C2ED8, compacts ARAM (0x800C2CD4), marks the bank unloaded
// and frees its slot in the bank table (0x80204A60, 32 {bank, id} pairs: bank 0, id -1).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SOUND_UP W(0x80259730u)
#define SAMPLE_BYTES W(0x8025BDA8u)
#define FREE_COUNT W(0x80259788u)
#define FREE_LIST 0x80204C9Cu
#define BANKS 0x80204A60u

extern "C" {
void func_800C03A8(const char *fmt, ...);                       // debug print
char *func_80082AD4(char *dst, const char *src);                // strcpy
uint32_t func_80082B58(const char *s);                          // strlen
void func_800C2DE8(uint32_t size, uint32_t *out);
void func_800C29DC(const char *path, uint32_t addr, uint8_t *hdr, uint32_t size);
void func_800C880C(void *base, uint32_t n, uint32_t size, void *compare);   // qsort
void func_800C2CD4(void);
}

extern "C" uint8_t *func_800C2594(uint8_t *hdr, const char *name) {
    char path[0x100];
    if (SOUND_UP == 0)
        return 0;
    func_800C03A8((const char *)0x800F9494u);
    W((uint32_t)hdr + 0x38) = W((uint32_t)hdr + 4) + (uint32_t)hdr;
    func_80082AD4(path, name);
    uint32_t i = func_80082B58(path);
    while (path[i] != '.')
        i--;
    path[i + 1] = 'g';
    path[i + 2] = 'c';
    path[i + 3] = 'k';
    path[i + 4] = 0;
    uint32_t size = W((uint32_t)hdr + 0x24);
    if (size != 0) {
        func_800C2DE8(size, (uint32_t *)(hdr + 0x2C));
        uint32_t s = W((uint32_t)hdr + 0x24);
        SAMPLE_BYTES = SAMPLE_BYTES + s;
        func_800C29DC(path, W((uint32_t)hdr + 0x30), hdr, s);
    }
    return hdr;
}

extern "C" void func_800C2694(uint8_t *hdr) {
    if (SOUND_UP == 0)
        return;
    func_800C03A8((const char *)0x800F94D4u);
    if (hdr == 0 || W((uint32_t)hdr) == 0)
        return;
    uint32_t k = FREE_COUNT;
    uint32_t e = FREE_LIST + k * 0xC;
    W(e) = W((uint32_t)hdr + 0x2C);
    W(e + 8) = W((uint32_t)hdr + 0x34);
    W(e + 4) = W((uint32_t)hdr + 0x30);
    W(e) = 1;
    FREE_COUNT = k + 1;
    func_800C880C((void *)FREE_LIST, k + 1, 0xC, (void *)0x800C2ED8u);
    func_800C2CD4();
    W((uint32_t)hdr) = 0;
    for (uint32_t i = 0; i <= 0x1F; i++) {
        if (W(BANKS + i * 8) == (uint32_t)hdr) {
            W(BANKS + i * 8) = 0;
            W(BANKS + i * 8 + 4) = 0xFFFFFFFF;
            break;
        }
    }
}
