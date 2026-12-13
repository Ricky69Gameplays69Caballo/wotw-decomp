// Beach special event setup. CBeachSE::LoadAndInitialiseData (0x80067998) looks up the seven beach models, loads
// the wave mesh (+4) and its animation state, records for each of the ten beach objects (names 5 bytes apart at
// 0x80183178) its height from the table at 0x801831AC and its scaled size, and copies the per-vertex alpha bytes
// of the sea model (+0x3F21) to +0x3F40. 0x80067BD4 starts a round: a random 10..15 second wave delay, the two sea
// models' texture scroll applied and reset (func_8007A82C), the mesh animation and fade reset, the boat model
// copied twice (+0x3E84 and +0x3288), the two crab spawn points (the arena spawn block, raised and pushed out) and
// both camera effects cleared.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F5000u + (off))
#define NONE 0xC7

extern "C" {
uint8_t func_800B6CC8(uint32_t scene, const char *name);
void func_8003EAFC(const char *name, uint8_t *mesh);
uint16_t func_800AF400(uint8_t *mesh, uint16_t a);
void func_800B1B00(uint32_t geometry, void *iter, int kind);
int func_800B1EC4(void *iter);
uint32_t func_80004C18(uint32_t lo, uint32_t hi);                       // random in range
void func_8007A82C(uint32_t geometry, uint16_t scroll);
}

extern "C" void func_80067998(uint8_t *self) {
    uint32_t iter[0x10];
    volatile uint8_t *it = (volatile uint8_t *)iter;
    B(self + 0x3F20) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5AECu);
    B(self + 0x3F21) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5AF4u);
    B(self + 0x3F22) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5AFCu);
    B(self + 0x4660) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5B04u);
    B(self + 0x4661) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5B0Cu);
    B(self + 0x4662) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5B14u);
    B(self + 0x4663) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5B1Cu);
    func_8003EAFC((const char *)0x800F5B24u, self + 4);
    W(self + 0x204C) = 0;
    H(self + 0x206A) = 0;
    B(self + 0x206C) = 0xFF;
    H(self + 0x206E) = 0x20;
    H(self + 0x2076) = 0xFFFF;
    H(self + 0x2722) = func_800AF400(self + 4, 0);
    H(self + 0x3F2C) = 0;
    H(self + 0x3F30) = 0;
    H(self + 0x3F2E) = 0;
    for (int k = 0; k < 10; k++) {
        uint32_t off = func_800B6CC8(MGR + 0x1E0, (const char *)(0x80183178u + k * 5)) * 0x9C;
        uint32_t m = MGR;
        float s = F(W(W(m + 0x1E8) + off) + 0x2C);
        F(self + 0x45E8 + k * 0xC) = F(0x801831ACu + k * 4);
        F(self + 0x45EC + k * 0xC) = s * F(W(W(m + 0x1E8) + off) + 0x14);
        F(self + 0x45F0 + k * 0xC) = s * F(W(W(m + 0x1E8) + off) + 0x18);
    }
    uint8_t *dst = self + 0x3F40;
    func_800B1B00(W(MGR + 0x1E8) + B(self + 0x3F21) * 0x9C, (void *)it, 2);
    while (func_800B1EC4((void *)it) != 0) {
        int n = *(volatile int *)(it + 0x28);
        uint32_t v = *(volatile uint32_t *)(it + 0x2C);
        for (int i = 0; i != n; i++, v += 4)
            *dst++ = B(v + 3);
    }
}

extern "C" void func_80067BD4(uint8_t *self) {
    uint32_t delay = func_80004C18(10, 15);
    B(self + 0x4668) = 0;
    W(self + 0x3F24) = delay;
    uint16_t scroll = H(self + 0x3F2C) + H(self + 0x3F30);
    H(self + 0x3F2C) = scroll;
    W(self + 0x3F28) = 0;
    W(self + 0x45E4) = 0;
    func_8007A82C(W(MGR + 0x1E8) + B(self + 0x3F20) * 0x9C, scroll);
    H(self + 0x3F30) = 0;
    H(self + 0x3F2C) = 0;
    func_8007A82C(W(MGR + 0x1E8) + B(self + 0x3F21) * 0x9C, H(self + 0x3F2E));
    B(self + 0x3E7C) = 0;
    B(self + 0x2720) = 0;
    B(self + 0x3280) = 0;
    float one = K(0xB44);
    H(self + 0x2068) = 0;
    H(self + 0x3F2E) = 0;
    H(self + 0x2064) = 0;
    H(self + 0x2066) = 1;
    F(self + 0x2060) = one;
    F(self + 0x3F3C) = one;
    F(self + 0x3F38) = one;
    F(self + 0x2724) = one;
    uint32_t g = W(MGR + 0x1E8) + func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5B3Cu) * 0x9C;
    for (int k = 0; k < 0x9C; k += 4)
        W(self + 0x3E84 + k) = W(g + k);
    for (int k = 0; k < 0x9C; k += 4)
        W(self + 0x3288 + k) = W(self + 0x3E84 + k);
    float out = K(0xB48), up = K(0xB4C);
    uint32_t m = W(MGR + 0x4F8);
    F(self + 0x45C8) = F(m + 0) + out;
    F(self + 0x45CC) = F(m + 4) + up;
    F(self + 0x45D0) = F(m + 8);
    F(self + 0x45D4) = F(m + 0xC);
    F(self + 0x45D8) = F(m + 0x10) + up;
    B(self + 0x45E1) = NONE;
    B(self + 0x45E0) = NONE;
    F(self + 0x45DC) = F(m + 0x14) + out;
}
