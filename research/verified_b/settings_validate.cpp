// Settings validation (0x80029C74, func_80029C74). Checks the settings block at 0x801A5B48 after loading a save:
// every flag word (+0xA4 .. +0xB8, the 11 arena unlocks +0x44 and 13 more unlocks +0x70) must be 0 or 1, both volumes
// within [F(0x800F26BC), F(0x800F26B8)], the round time 60 / 90 / 120 / unlimited, the rounds 1 / 3 / 5 and the byte
// +0xBC at most 5. Otherwise the defaults are restored (func_80029B14). Returns whether the settings were valid.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SW(a) (*(volatile int32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define G(off) (0x801A5B48u + (off))

extern "C" void func_80029B14(void);                                   // default settings

static inline int volume_ok(float v) {
    if (v > F(0x800F26B8u))
        return 0;
    return !(v < F(0x800F26BCu));
}

extern "C" int func_80029C74(void) {
    int ok = W(G(0xB4)) <= 1;
    if (W(G(0xB0)) > 1) ok = 0;
    if (W(G(0xAC)) > 1) ok = 0;
    if (W(G(0xA8)) > 1) ok = 0;
    if (W(G(0xA4)) > 1) ok = 0;
    if (W(G(0xB8)) > 1) ok = 0;
    for (int k = 0; k < 11; k++)
        if (W(G(0x44) + k * 4) > 1)
            ok = 0;
    for (int k = 0; k < 13; k++)
        if (W(G(0x70) + k * 4) > 1)
            ok = 0;
    if (!volume_ok(F(0x801A5C08u)))
        ok = 0;
    if (!volume_ok(F(0x801A5C0Cu)))
        ok = 0;
    int t = SW(0x801A5C10u);
    if (t != -1 && t != 0x3C && t != 0x5A && t != 0x78)
        ok = 0;
    int r = B(0x801A5C14u);
    if (r != 1 && r != 3 && r != 5)
        ok = 0;
    if (B(0x801A5C04u) > 5)
        ok = 0;
    if (ok == 0)
        func_80029B14();
    return ok;
}
