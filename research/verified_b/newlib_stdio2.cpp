// newlib stdio (FILE layout as in newlib_stdio1.cpp): fgetpos (0x800E1E7C, returns 1 when ftell failed, as linked here)
// and fread (0x800E1F3C: drain the buffer with the byte-copy helper 0x800E1F10, refill through __srefill, and report
// the number of whole items on a short read).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
int32_t func_800E2054(uint32_t fp);                                // ftell
uint32_t func_800E1F10(uint32_t dst, uint32_t src, int32_t n);     // byte copy
int func_800C8504(uint32_t fp);                                    // __srefill

int func_800E1E7C(uint32_t fp, uint32_t pos) {   // fgetpos
    int32_t v = func_800E2054(fp);
    W(pos) = (uint32_t)v;
    return v == -1;
}

uint32_t func_800E1F3C(uint32_t buf, uint32_t size, uint32_t count, uint32_t fp) {   // fread
    uint32_t resid = count * size;
    if (resid == 0)
        return 0;
    if ((int32_t)W(fp + 4) < 0)
        W(fp + 4) = 0;
    uint32_t total = resid;
    uint32_t p = buf;
    uint32_t r = W(fp + 4);
    while (resid > r) {
        resid -= r;
        func_800E1F10(p, W(fp), (int32_t)r);
        p += r;
        W(fp) = W(fp) + r;
        if (func_800C8504(fp))
            return (total - resid) / size;
        r = W(fp + 4);
    }
    func_800E1F10(p, W(fp), (int32_t)resid);
    W(fp + 4) = W(fp + 4) - resid;
    W(fp) = W(fp) + resid;
    return count;
}
}
