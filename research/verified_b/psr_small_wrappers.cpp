// Small PSR / runtime wrappers around 0x800C0D28..0x800C4CBC: halfword-scaled forwards of an object's handle (+4),
// a 256-byte block copy, the heap range check, a guarded flush, a handle release and the 64-entry id <-> value
// table lookups at 0x80208E1C.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SDA(x) W(0x802613A0u - (x))
#define ID_TABLE 0x80208E1Cu

extern "C" {
void func_800CCDA0(uint32_t handle, uint32_t bytes);
void func_800CCDF4(uint32_t handle, uint32_t bytes);
void func_800C198C(void *dst, void *src, uint32_t n);
int func_8008254C(const char *fmt, ...);                         // printf
void func_800C2A64(void);
void func_800CCB28(uint32_t handle, int mode);

void func_800C0D28(uint8_t *obj, uint32_t count) {
    uint32_t h = W((uint32_t)obj + 4);
    if (h != 0)
        func_800CCDA0(h, count << 1);
}

void func_800C0D58(uint8_t *obj, uint32_t count) {
    uint32_t h = W((uint32_t)obj + 4);
    if (h != 0)
        func_800CCDF4(h, count << 1);
}

uint8_t *func_800C0DAC(uint8_t *dst, void *src) {
    func_800C198C(src, dst, 0x100);
    return dst + 0x100;
}

int func_800C0DE8(uint32_t addr, uint32_t len) {
    uint32_t lo = SDA(0x7C6C), hi = lo + 0x98000, end = addr + len;
    if (addr < lo || addr > hi) {
        func_8008254C((const char *)0x800F90CCu);
        return 0;
    }
    if (end < lo || end > hi) {
        func_8008254C((const char *)0x800F90F4u);
        return 0;
    }
    return 1;
}

void func_800C2310(void) {
    if (SDA(0x7C30) != 0)
        func_800C2A64();
}

void func_800C4470(uint8_t *obj) {
    if (obj != 0 && W((uint32_t)obj + 4) != 0)
        func_800CCB28(W((uint32_t)obj + 4), 1);
}

int func_800C4C84(int value) {
    uint32_t e = ID_TABLE;
    for (int i = 0; i < 0x40; i++, e += 8)
        if ((int)W(e + 4) == value)
            return W(e);
    return -1;
}

int func_800C4CBC(int id) {
    uint32_t e = ID_TABLE;
    for (int i = 0; i < 0x40; i++, e += 8)
        if ((int)W(e) == id)
            return W(e + 4);
    return -1;
}
}
