// Cabin special event render (0x8006BB94). Draws the five deck models under the cabin lighting (+0x1E4), then for
// each active player: a player under water (the sound block's per-player flag) wearing the diving state (bit 0x10000
// of +0xB900) gets his helmet (+0x314 + p * 0x9C) and its bubble model (+0x584 / +0x7F4 by a 120-tick cycle +0xA74)
// placed on his head (W(+0x17BC) position, raised by +0xA64) with his orientation (+0xA78 + p * 0x40) at their scale;
// and his five splash rings (+0xC18 + p * 0x3FC, 0xCC each) are drawn where active. While the water rises (+0x1C14
// == 2) the four water planes, nine floating crates and four floating planks are drawn relative to the waterline
// (+0x1C08).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F5000u + (off))
#define GEO(b) (W(MGR + 0x1E8) + (b) * 0x9C)

extern "C" {
void func_800B8B68(uint32_t scene, uint32_t geometry);
void func_800B5D58(void *light);
void func_800045B8(float *m, float *axis, float scale);
}

// Scaled orientation rows from mtx, w column zeroed, position on the head (q) raised by lift.
static inline void place(uint8_t *g, uint8_t *mtx, uint32_t q, float lift, float zero, float one) {
    float s = F(W(g) + 0x2C);
    F(g + 0x10) = F(mtx + 0x00) * s;
    F(g + 0x14) = F(mtx + 0x04) * s;
    F(g + 0x18) = F(mtx + 0x08) * s;
    F(g + 0x20) = F(mtx + 0x10) * s;
    F(g + 0x24) = F(mtx + 0x14) * s;
    F(g + 0x28) = F(mtx + 0x18) * s;
    F(g + 0x30) = F(mtx + 0x20) * s;
    F(g + 0x34) = F(mtx + 0x24) * s;
    float m10 = F(mtx + 0x28);
    F(g + 0x1C) = zero;
    F(g + 0x2C) = zero;
    F(g + 0x38) = m10 * s;
    F(g + 0x3C) = zero;
    F(g + 0x4C) = one;
    F(g + 0x40) = F(q + 0x30);
    F(g + 0x44) = F(q + 0x34) + lift;
    F(g + 0x48) = F(q + 0x38);
}

static inline void rows(uint32_t g, volatile float *m) {
    F(g + 0x10) = m[0];
    F(g + 0x14) = m[1];
    F(g + 0x18) = m[2];
    F(g + 0x20) = m[3];
    F(g + 0x24) = m[4];
    F(g + 0x28) = m[5];
    F(g + 0x30) = m[6];
    F(g + 0x34) = m[7];
    F(g + 0x38) = m[8];
}

static inline void plane(uint8_t *self, int model, float dx, float dy, float dz, float one) {
    uint32_t g = GEO(B(self + model));
    F(g + 0x40) = F(self + 0x1C08) + dx;
    F(g + 0x44) = F(self + 0x1C0C) - dy;
    F(g + 0x4C) = one;
    F(g + 0x48) = F(self + 0x1C10) - dz;
    func_800B8B68(MGR + 0x1E0, g);
}

extern "C" void func_8006BB94(uint8_t *self) {
    float m[9], axis[3];
    for (uint8_t i = 0; i != 5; i++)
        func_800B8B68(MGR + 0x1E0, GEO(B(self + 0x1DD + i)));
    func_800B5D58(self + 0x1E4);
    for (uint8_t p = 0; (int)p != (int)B(MGR + 0x2D874); p++) {
        uint32_t pl = MGR + p * 0xB400;
        if (W(pl + 0xB8A8) == 0)
            continue;
        if (W(W(MGR + 0x2D888) + 0x88 + p * 4) != 0 && (W(pl + 0xB900) & 0x10000) != 0) {
            uint8_t *ctr = self + 0xA74 + p;
            uint8_t c = B(ctr) + 1;
            B(ctr) = c;
            if (c == 0x78)
                B(ctr) = 0;
            uint8_t *helmet = self + 0x314 + p * 0x9C;
            uint8_t *bubble = self + (B(ctr) <= 0x63 ? 0x584 : 0x7F4) + p * 0x9C;
            uint8_t *mtx = self + 0xA78 + p * 0x40;
            uint32_t q = W(MGR + p * 0xB400 + 0x17BC);
            float zero = K(0xEA0), one = K(0xEA4);
            place(helmet, mtx, q, F(self + 0xA64 + p * 4), zero, one);
            place(bubble, mtx, q, F(self + 0xA64 + p * 4), zero, one);
            func_800B8B68(MGR + 0x1E0, (uint32_t)helmet);
            func_800B8B68(MGR + 0x1E0, (uint32_t)bubble);
        }
        float ring = K(0xEA8);
        for (uint8_t k = 0; k != 5; k++) {
            uint32_t o = k * 0xCC + p * 0x3FC;
            if (W(self + 0xCD8 + o) == 0)
                continue;
            *(volatile uint32_t *)&axis[0] = W(self + 0xC30 + o);
            *(volatile uint32_t *)&axis[1] = W(self + 0xC34 + o);
            *(volatile uint32_t *)&axis[2] = W(self + 0xC38 + o);
            uint32_t g = (uint32_t)(self + 0xC3C + o);
            func_800045B8(m, axis, F(W(g) + 0x2C) * ring);
            rows(g, m);
            F(g + 0x40) = F(self + 0xC18 + o);
            F(g + 0x44) = F(self + 0xC1C + o);
            F(g + 0x48) = F(self + 0xC20 + o);
            func_800B8B68(MGR + 0x1E0, g);
        }
    }
    if (B(self + 0x1C14) == 2) {
        float one = K(0xEA4);
        plane(self, 0x1D9, K(0xEAC), K(0xEB0), K(0xEB4), one);
        float side = K(0xEB8);
        plane(self, 0x1DA, side, K(0xEBC), K(0xEC0), one);
        plane(self, 0x1DC, side, K(0xEC4), K(0xEC8), one);
        plane(self, 0x1DB, K(0xECC), K(0xED0), K(0xED4), one);
        for (uint8_t k = 0; k != 9; k++) {
            uint8_t *e = self + k * 0x24;
            uint32_t g = GEO(B(e + 0x1C));
            *(volatile uint32_t *)&axis[0] = W(e + 0x10);
            *(volatile uint32_t *)&axis[1] = W(e + 0x14);
            *(volatile uint32_t *)&axis[2] = W(e + 0x18);
            func_800045B8(m, axis, F(W(g) + 0x2C));
            rows(g, m);
            F(g + 0x40) = F(self + 0x1C08) + F(e + 4);
            F(g + 0x44) = F(self + 0x1C0C) + F(e + 8);
            F(g + 0x4C) = one;
            F(g + 0x48) = F(self + 0x1C10) + F(e + 0xC);
            func_800B8B68(MGR + 0x1E0, g);
        }
        one = K(0xEA4);
        for (uint8_t k = 0; k != 4; k++) {
            uint8_t *e = self + k * 0x24;
            uint32_t g = GEO(B(e + 0x160));
            F(g + 0x40) = F(self + 0x1C08) + F(e + 0x148);
            F(g + 0x44) = F(self + 0x1C0C) + F(e + 0x14C);
            F(g + 0x4C) = one;
            F(g + 0x48) = F(self + 0x1C10) + F(e + 0x150);
            func_800B8B68(MGR + 0x1E0, g);
        }
    }
    func_800B5D58(0);
}
