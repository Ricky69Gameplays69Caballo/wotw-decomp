// Special events: Banquet (0x80065BF4 CBanquetSE::LoadAndInitialiseData, 0x80065CC4 reset, 0x80065DEC stop) and
// Hell (0x8006DC18 CHellSE::LoadAndInitialiseData, 0x8006DC7C animation reset, 0x8006DCF8 stop). The stop
// routines release the camera effects they hold (0xC7 = none); Hell's stop also clears the players' pushes.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define TICKS_PER_SEC W(0x800FC960u)
#define K(off) F(0x800F5000u + (off))
#define NONE 0xC7

extern "C" {
int func_800B6CC8(uint32_t scene, const char *name);                    // model index by name
void func_8003EAFC(const char *name, uint8_t *model);
uint16_t func_800AF400(uint8_t *model, int v);
int func_80004C18(int lo, int hi);                                     // DUN_RandomNumber
void func_8002B37C(uint32_t camera, int effect);
int func_8000C314(uint8_t *bad, const char *name);                    // APP_LoadBAD
void *func_80082874(void *p, int c, uint32_t n);                       // memset
void func_80043814(uint32_t player, float *v, float k);
}

extern "C" void LoadAndInitialiseData__10CBanquetSE(uint8_t *self) {
    B(self + 4) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F593Cu);
    B(self + 5) = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F5944u);
    func_8003EAFC((const char *)0x800F594Cu, self + 8);
    H(self + 0x206E) = 0;
    B(self + 0x2070) = 0xFF;
    H(self + 0x207A) = 0xFFFF;
    W(self + 0x2050) = 0;
    H(self + 0x2072) = 0x20;
    H(self + 0x3096) = func_800AF400(self + 8, 0);
    F(self + 0x30A8) = K(0x96C);
    B(self + 0x309C) = 0;
    F(self + 0x30A0) = K(0x964);
    F(self + 0x30A4) = K(0x968);
}

extern "C" void func_80065CC4(uint8_t *self) {
    B(self + 0x30D4) = 0;
    W(self + 0x30D0) = func_80004C18(TICKS_PER_SEC * 0x28, TICKS_PER_SEC * 0x32);
    F(self + 0x30DC) = K(0x97C);
    F(self + 0x30F4) = K(0x970);
    F(self + 0x30F8) = K(0x974);
    F(self + 0x30FC) = K(0x978);
    F(self + 0x30E0) = K(0x980);
    F(self + 0x30E4) = K(0x984);
    F(self + 0x30E8) = K(0x988);
    F(self + 0x30EC) = K(0x98C);
    F(self + 0x30F0) = K(0x990);
    F(self + 0x2064) = K(0x994);
    H(self + 0x206A) = 1;
    B(self + 0x309C) = 0;
    W(self + 0x30B0) = 0;
    F(self + 0x30B8) = K(0x99C);
    F(self + 0x3098) = K(0x994);
    H(self + 0x2068) = 0;
    H(self + 0x206C) = 0;
    B(self + 0x3094) = 0;
    W(self + 0x30AC) = 0;
    F(self + 0x30B4) = K(0x998);
    F(self + 0x30BC) = K(0x998);
    B(self + 0x30CD) = NONE;
    F(self + 0x30C4) = K(0x9A0);
    F(self + 0x30C8) = K(0x998);
    F(self + 0x30C0) = K(0x998);
    B(self + 0x30CC) = NONE;
}

static inline void release(uint8_t *slot) {
    uint8_t effect = B(slot);
    if (effect != NONE) {
        func_8002B37C(W(MGR + 0x2D878), effect);
        B(slot) = NONE;
    }
}

extern "C" void func_80065DEC(uint8_t *self) {
    B(self + 0x32B0) = 5;
    W(self + 0x30D0) = 0;
    W(self + 0x30AC) = 0;
    W(self + 0x30B0) = 0;
    B(self + 0x30D4) = 0;
    B(self + 0x3450) = 5;
    release(self + 0x30CC);
    release(self + 0x30CD);
}

extern "C" int LoadAndInitialiseData__7CHellSE(uint8_t *self) {
    int idx = func_800B6CC8(MGR + 0x1E0, (const char *)0x800F6084u);
    W(self + 0x20) = W(MGR + 0x1E8) + idx * 0x9C;
    return func_8000C314(self + 4, (const char *)0x800F608Cu);
}

extern "C" void func_8006DC7C(uint8_t *self) {
    uint32_t rec = W(self + 0x14);
    for (uint8_t i = 0; (int)i != (int)W(self + 8); i++, rec += 0x20) {
        W(self + 0x18 + i * 4) = W(rec + 4);
        B(self + 0x1C + i) = 0;
    }
    for (uint8_t k = 0; k != 4; k++) {
        W(self + 0x24 + k * 0x18) = 0;
        B(self + 0x38 + k * 0x18) = NONE;
    }
}

extern "C" void func_8006DCF8(uint8_t *self) {
    for (uint8_t k = 0; k != 4; k++)
        release(self + 0x38 + k * 0x18);
    float push[3];
    func_80082874(push, 0, 0xC);
    for (uint8_t p = 0; p < B(MGR + 0x2D874); p++)
        if (W(MGR + p * 0xB400 + 0xB8A8) != 0)
            func_80043814(MGR + 0x520 + p * 0xB400, push, F(0x800F60A0u));
}
