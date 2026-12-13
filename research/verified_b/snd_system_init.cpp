// Sound system setup. 0x800C0F9C lays out ARAM for the stream system: the region starts 0x28000 past the ARAM base
// (small-data 0x80259734) and its length is the given size less 64 KB plus the base size (0x80259738); it
// initialises the ARAM heap there (0x800C198C), records the region and the area 32 KB in (stream state 0x80204970
// +0xBC..+0xC8), clears the state, sets no current stream (+0xEC = -1) and the busy flag (0x80259760), and reports
// both sizes. 0x800C10D0 registers a loaded sound bank when sound is up (0x80259730): it turns the header's
// offsets (+0x10 / +0x14) into pointers, builds the bank's path from its name (strcpy 0x80082AD4, 0x800C2EE8) and
// loads it (0x800C1894) unless loading is suspended (0x80204970 +0), reporting a failure; returns the header or 0.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define STATE 0x80204970u
#define SDA(off) W(0x802613A0u - (off))

extern "C" {
void func_800C198C(uint32_t base, uint32_t len);
void func_800C0460(const char *fmt, ...);                       // debug print
void func_800C03A8(const char *fmt, ...);                       // debug print
char *func_80082AD4(char *dst, const char *src);                // strcpy
void func_800C2EE8(const char *name, char *path, int len);
int func_800C1894(const char *path);
}

extern "C" void func_800C0F9C(uint32_t size) {
    uint32_t base = SDA(0x7C6C) + 0x28000;
    uint32_t len = SDA(0x7C68) + (size - 0x10000);
    func_800C198C(base, len);
    W(STATE + 0xC0) = base + 0x8000;
    W(STATE + 0xC8) = len + 0x8000;
    W(STATE + 0) = 0;
    W(STATE + 0xEC) = 0xFFFFFFFF;
    SDA(0x7C40) = 0;
    W(STATE + 0xBC) = base;
    W(STATE + 0xC4) = len;
    static const uint8_t zeroed[] = {0xC, 4, 8, 0x14, 0x18, 0x10, 0x20, 0x24, 0xB4, 0xB8, 0xA4, 0xA8, 0xAC, 0xD0,
                                     0xB0, 0xD4, 0xCC, 0x1C, 0xDC, 0xD8, 0x28, 0xE0, 0xE4, 0xE8};
    for (unsigned k = 0; k < sizeof(zeroed); k++)
        W(STATE + zeroed[k]) = 0;
    func_800C0460((const char *)0x800F9140u, len);
    func_800C0460((const char *)0x800F915Cu, W(STATE + 0xC8));
}

extern "C" uint8_t *func_800C10D0(uint8_t *hdr, const char *name) {
    char path[0x100];
    if (SDA(0x7C70) == 0)
        return 0;
    func_800C03A8((const char *)0x800F9174u);
    if (hdr == 0)
        return 0;
    uint32_t a = W((uint32_t)hdr + 0x10) + (uint32_t)hdr;
    uint32_t b = W((uint32_t)hdr + 0x14) + (uint32_t)hdr;
    W((uint32_t)hdr + 0xC) = 0;
    W((uint32_t)hdr + 0x10) = a;
    W((uint32_t)hdr + 0x14) = b;
    func_80082AD4(path, name);
    func_800C2EE8(name, path, 0x100);
    if (W(STATE) == 0 && func_800C1894(path) == 0) {
        func_800C03A8((const char *)0x800F9190u);
        return 0;
    }
    return hdr;
}
