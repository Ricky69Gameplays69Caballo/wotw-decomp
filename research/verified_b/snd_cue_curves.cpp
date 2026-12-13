// Cue parameter curves (0x800BE838, func_800BE838): for every curve of the cue definition (count at def +0x98, 12-byte
// entries: point list, target, point count) evaluates the piecewise-linear curve at the cue clock (+0x20, wrapped to the curve
// length) and applies it to every voice: 0 volume, 1 pitch (scaled), 2 / 3 the two global pan controls. Then advances the clock.
#include <stdint.h>
extern "C" {

void func_800C5590(uint32_t voice, float vol);              // set volume
void func_800C5634(uint32_t voice, float pitch);            // set pitch
void func_800C5870(uint32_t voice, float a, float b);       // set pan pair

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define B(p, off) (*(uint8_t *)((uint8_t *)(p) + (off)))
#define F(p, off) (*(float *)((uint8_t *)(p) + (off)))
#define gFrameTicks (*(int32_t *)0x80259D70u)
#define gPanA (*(float *)0x80189DC4u)
#define gPanB (*(float *)0x80189DD8u)

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

void func_800BE838(uint8_t *cue) {
    float panA = *(float *)0x800F8A14u;
    float panB = panA;
    int pending = 0;
    uint32_t c;

    for (c = 0; c < B(W(cue, 8), 0x98); c++) {
        uint8_t *def = (uint8_t *)W(cue, 8);
        uint8_t *cur = def + c * 12;
        uint32_t n = H(cur, 8);
        uint8_t *pts, *seg;
        uint32_t len, t, k, v;
        float frac, one, val;

        if (n <= 1) continue;
        len = W(W(def, c * 12) + n * 8, -8);
        t = len ? W(cue, 0x20) % len : 0;
        pts = (uint8_t *)W(cur, 0);
        k = 0;
        if (t >= W(pts, 8)) {
            uint8_t *q = pts + 8;
            do {
                q += 8;
                k++;
            } while (t >= W(q, 0));
        }
        seg = pts + k * 8;
        frac = ((float)t - (float)W(seg, 0)) / (float)(W(seg, 8) - W(seg, 0));
        one = *(float *)0x800F8A20u;
        val = fmadds(frac, F(seg, 0xC), (one - frac) * F(seg, 4));
        for (v = 0; v < W(cue, 0x6C); v = (v + 1) & 0xFF) {
            switch (W(cur, 4)) {
            case 0:
                func_800C5590(W(cue, 0x2C + v * 4), val);
                break;
            case 1:
                func_800C5634(W(cue, 0x2C + v * 4), F(cue, 0x11C) * (val + one));
                break;
            case 2:
                gPanA = val;
                panA = val;
                pending = 1;
                break;
            case 3:
                gPanB = val;
                panB = val;
                pending = 1;
                break;
            }
            if (pending) {
                pending = 0;
                func_800C5870(W(cue, 0x2C + v * 4), panA, panB);
            }
        }
    }
    W(cue, 0x20) += gFrameTicks;
}
}
