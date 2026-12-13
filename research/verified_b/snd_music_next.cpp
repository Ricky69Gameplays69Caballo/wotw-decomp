// Music queue callback (0x800C12CC, func_800C12CC): records the requested track / position in the music stream state and,
// unless deferred, works out how many samples remain until the current section's next loop boundary (switching
// immediately when it lands exactly on one).
#include <stdint.h>
extern "C" {

void func_800C03A8(const char *fmt, ...);    // report
void func_800C21AC(void);                    // switch section now

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (0x802613A0u - (off))
#define gMusic ((uint8_t *)0x80204970u)

static inline float fmsubs(float a, float b, float c) {
    float r;
    __asm__("fmsubs %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

void func_800C12CC(uint32_t track, uint32_t position, uint32_t unused, uint32_t deferred) {
    uint8_t *tbl;
    uint32_t sec, idx, len, pos, n, left;
    float flen, fpos;

    if (!W(SDA(0x7C70), 0)) return;
    func_800C03A8((const char *)0x800F9244u);
    if (!W(SDA(0x7C48), 0)) {
        func_800C03A8((const char *)0x800F9260u);
        return;
    }
    if (!track) return;
    W(gMusic, 0xB0) = position;
    W(gMusic, 0xA8) = track;
    if (deferred) return;
    tbl = (uint8_t *)W(gMusic, 0xA4);
    idx = W(gMusic, 0xAC);
    if (idx >= W(tbl, 8)) return;
    sec = W(W(tbl, 0x14) + idx * 12, 0);
    len = W(W(tbl, 0x10) + sec * 0xC8, 4);
    pos = W(gMusic, 0xD4);
    flen = (float)len;
    fpos = (float)pos;
    n = (uint32_t)(fpos / flen);
    left = (uint32_t)fmsubs((float)(n + 1), flen, fpos);
    if (left == 0) func_800C21AC();
    else W(gMusic, 0xEC) = left;
}
}
