// AXFX reverb (high quality) setup (0x800CD048, func_800CD048). Rejects out-of-range parameters (coloration, mix and damping
// in [0, 1], time in [0.01, 10] s, pre-delay in [0, 0.1] s), clears the 0x13C-byte work area, allocates for each of the 3
// channels two comb and two all-pass delay lines (lengths from 0x8018E3C0) through the AXFX alloc hook, sets each comb's
// feedback to 10^(-3 * length / (time * 32000)), stores the parameters and allocates the pre-delay lines. Any failed allocation
// releases everything (0x800CD878) and returns 0.
#include <stdint.h>
extern "C" {

void func_80082874(void *dst, int c, uint32_t n);   // memset
void func_800CD878(uint8_t *rv);                   // release the delay lines
float func_800D1554(float x, float y);             // powf

typedef void *(*AllocFn)(uint32_t size);
#define ALLOC (*(AllocFn *)0x80259898u)
#define K(off) (*(float *)(0x802613A0u - (off)))
#define W(p, off) (*(int32_t *)((uint8_t *)(p) + (off)))
#define F(p, off) (*(float *)((uint8_t *)(p) + (off)))
#define LEN ((const uint32_t *)0x8018E3C0u)

// delay line {s32 inPoint, s32 outPoint, s32 length (bytes), float *buf, float lastOutput}
static inline int alloc_line(uint8_t *dl, uint32_t samples, float zero) {
    uint32_t n = samples + 2;
    uint32_t bytes = n * 4;
    W(dl, 8) = bytes;
    W(dl, 0xC) = (int32_t)(uintptr_t)ALLOC(bytes);
    if (!W(dl, 0xC)) return 0;
    func_80082874((void *)(uintptr_t)W(dl, 0xC), 0, bytes);
    F(dl, 0x10) = zero;
    W(dl, 4) = W(dl, 0) - (int32_t)((n >> 1) << 2);
    while (W(dl, 4) < 0) W(dl, 4) += W(dl, 8);
    W(dl, 0) = 0;
    W(dl, 4) = 0;
    return 1;
}

static inline void set_delay(uint8_t *dl, uint32_t samples) {
    W(dl, 4) = W(dl, 0) - (int32_t)(samples << 2);
    while (W(dl, 4) < 0) W(dl, 4) += W(dl, 8);
}

int func_800CD048(uint8_t *rv, float coloration, float time, float mix, float damping, float predelay) {
    float zero, t;
    uint8_t c, k;

    if (coloration < K(0x6648) || coloration > K(0x6644) || time < K(0x6640) || time > K(0x663C) || mix < K(0x6648) ||
        mix > K(0x6644) || damping < K(0x6648) || damping > K(0x6644) || predelay < K(0x6648) || predelay > K(0x6638))
        return 0;
    func_80082874(rv, 0, 0x13C);
    t = K(0x6634) * time;
    zero = K(0x6648);
    for (c = 0; c < 3; c++) {
        for (k = 0; k < 2; k++) {
            uint8_t *dl = rv + 0x78 + (c * 2 + k) * 0x14;
            if (!alloc_line(dl, LEN[k], zero)) {
                func_800CD878(rv);
                return 0;
            }
            set_delay(dl, LEN[k]);
            F(rv, 0xF4 + (c * 2 + k) * 4) = func_800D1554(K(0x663C), (float)(int32_t)(LEN[k] * (uint32_t)-3) / t);
        }
        for (k = 0; k < 2; k++) {
            uint8_t *dl = rv + (c * 2 + k) * 0x14;
            if (!alloc_line(dl, LEN[2 + k], zero)) {
                func_800CD878(rv);
                return 0;
            }
            set_delay(dl, LEN[2 + k]);
        }
        F(rv, 0x10C + c * 4) = zero;
    }
    F(rv, 0xF0) = coloration;
    F(rv, 0x118) = mix;
    F(rv, 0x11C) = damping;
    if (F(rv, 0x11C) < K(0x6630)) F(rv, 0x11C) = K(0x6630);
    F(rv, 0x11C) = K(0x6644) - (K(0x6630) + K(0x662C) * F(rv, 0x11C));
    if (K(0x6648) != predelay) {
        W(rv, 0x120) = (int32_t)(K(0x6634) * predelay);
        for (c = 0; c < 3; c++) {
            W(rv, 0x124 + c * 4) = (int32_t)(uintptr_t)ALLOC((uint32_t)W(rv, 0x120) << 2);
            if (!W(rv, 0x124 + c * 4)) {
                func_800CD878(rv);
                return 0;
            }
            func_80082874((void *)(uintptr_t)W(rv, 0x124 + c * 4), 0, (uint32_t)W(rv, 0x120) << 2);
            W(rv, 0x130 + c * 4) = W(rv, 0x124 + c * 4);
        }
    } else {
        W(rv, 0x120) = 0;
        W(rv, 0x130) = 0;
        W(rv, 0x124) = 0;
        W(rv, 0x134) = 0;
        W(rv, 0x128) = 0;
        W(rv, 0x138) = 0;
        W(rv, 0x12C) = 0;
    }
    return 1;
}
}
