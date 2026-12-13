// Cabin special event reset (0x8006A2F0). Resets the cabin objects (nine from the position table 0x80183230, four
// from 0x801832AC, each with a random sway), the texture scrolls and event state, picks the start delay, and when
// loaded rebuilds the event box, copies each player's class-specific geometry (class table 0x8017D468 + class *
// 0xD8, type byte +0xD2) plus two shared pieces, kills the particles and restarts the animation list.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define TICKS_PER_SEC W(0x800FC960u)
#define K(off) F(0x800F5000u + (off))
#define NONE 0xC7

extern "C" {
float func_80004B70(void);                                             // DUN_frand
void func_8006A8AC(uint8_t *self, int partial);
int func_80004C18(int lo, int hi);                                     // DUN_RandomNumber
int func_800B6CC8(uint32_t scene, const char *name);                    // geometry index by name
void func_8007B9F8(uint32_t bank, uint8_t *handles);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static void copy_geometry(uint8_t *dst, int idx) {
    uint32_t src = W(MGR + 0x1E8) + idx * 0x9C;
    for (int k = 0; k < 0x9C; k += 4)
        W(dst + k) = W(src + k);
}

extern "C" void func_8006A2F0(uint8_t *self) {
    float one = K(0xDFC), sway = K(0xE04);
    F(self + 0x1C08) = K(0xDF8);
    F(self + 0x1C10) = K(0xE00);
    F(self + 0x1C0C) = one;
    for (uint16_t k = 0; k != 9; k++) {
        uint8_t *o = self + k * 0x24;
        W(o + 0x20) = 0;
        for (int j = 0; j < 3; j++)
            W(o + 4 + j * 4) = W(0x80183230u + k * 0xC + j * 4);
        F(o + 0x10) = one;
        F(o + 0x14) = one;
        F(o + 0x18) = one;
        F(o + 0x24) = fmadds(func_80004B70(), sway, sway);
    }
    one = K(0xDFC);
    sway = K(0xE04);
    for (uint16_t k = 0; k != 4; k++) {
        uint8_t *o = self + k * 0x24;
        W(o + 0x164) = 0;
        for (int j = 0; j < 3; j++)
            W(o + 0x148 + j * 4) = W(0x801832ACu + k * 0xC + j * 4);
        F(o + 0x154) = one;
        F(o + 0x158) = one;
        F(o + 0x15C) = one;
        F(o + 0x168) = fmadds(func_80004B70(), sway, sway);
    }
    B(self + 0x1D8) = 0;
    func_8006A8AC(self, 0);
    B(self + 0x1C14) = 0;
    W(self + 0x2E8) = 0;
    W(self + 0x2EC) = func_80004C18(TICKS_PER_SEC * 0x14, TICKS_PER_SEC * 0x1E);
    if (W(self + 0x2F4) != 0) {
        uint32_t a = W(MGR + 0x4F8);
        float lo = K(0xE08), hi = K(0xE0C);
        F(self + 0x2F8) = F(a) - lo;
        F(self + 0x2FC) = F(a + 4) + hi;
        F(self + 0x300) = F(a + 8);
        F(self + 0x304) = F(a + 0xC);
        F(self + 0x308) = F(a + 0x10) + hi;
        B(self + 0x311) = NONE;
        B(self + 0x312) = 0;
        F(self + 0x30C) = F(a + 0x14) - lo;
        B(self + 0x310) = NONE;
        for (uint16_t p = 0; (int)p != (int)B(MGR + 0x2D874); p++) {
            uint32_t cls = B(MGR + p * 0xB400 + 0xB8A3);
            static const uint32_t name[4] = {0x800F5DC8u, 0x800F5DD0u, 0x800F5DD8u, 0x800F5DE0u};
            static const uint32_t value[4] = {0x800F5E10u, 0x800F5E14u, 0x800F5E18u, 0x800F5E1Cu};
            uint8_t type = B(0x8017D468u + cls * 0xD8 + 0xD2);
            if (type > 3)
                continue;
            int idx = func_800B6CC8(MGR + 0x1E0, (const char *)name[type]);
            W(self + 0xA64 + p * 4) = W(value[type]);
            copy_geometry(self + 0x314 + p * 0x9C, idx);
            copy_geometry(self + 0x584 + p * 0x9C, func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5DE8u));
            copy_geometry(self + 0x7F4 + p * 0x9C, func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5DF0u));
        }
        for (uint16_t s = 0; s != 4; s++)
            for (uint8_t k = 0; k != 5; k++)
                W(self + 0xCD8 + s * 0x3FC + k * 0xCC) = 0;
        uint32_t rec = W(self + 0xB80);
        for (uint8_t i = 0; (int)i != (int)W(self + 0xB78); i++, rec += 0x20)
            W(self + 0xB8C + i * 4) = W(rec + 4);
    }
    func_8007B9F8(W(MGR + 0x2D894), self + 0xC10);
    W(self + 0xC0C) = 0;
    W(self + 0x2F4) = 1;
}
