// Small special-event handlers: empty / constant virtual methods of the event classes and a few one-liners.
// 0x8006796C (beach) and 0x8006C2B0 (cabin) report "event active" by setting bit 0 of *flags; 0x8006A878 /
// 0x8006CF38 release an event's sound handles; 0x8006977C loads the boxing event's model file; 0x800697A8 starts the
// animation list of an event object (ids from the 0x20-byte records at +0x14 into +0x18, frames +0x28 cleared).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_8007B9F8(uint32_t bank, uint8_t *handles);
int func_8000C314(uint8_t *bad, const char *name);                    // APP_LoadBAD
}

extern "C" int func_8006796C(uint8_t *self, int unused, uint8_t *flags) {
    if (W(self + 0x30AC) != 0)
        *(volatile uint8_t *)flags |= 1;
    return 0;
}

extern "C" void func_8006798C(void) {}
extern "C" int func_80067990(void) { return 0; }
extern "C" void func_80069C10(void) {}
extern "C" int func_80069C14(void) { return 0; }
extern "C" void func_80069C1C(void) {}
extern "C" void func_80069C20(void) {}
extern "C" int func_80069C24(void) { return 0; }

extern "C" int func_8006C2B0(uint8_t *self, int unused, uint8_t *flags) {
    if ((uint32_t)(B(self + 0x1C14) - 1) <= 1)
        *(volatile uint8_t *)flags |= 1;
    return 0;
}

extern "C" void func_8006C2D0(void) {}
extern "C" int func_8006C2D4(void) { return 0; }
extern "C" int func_8006DC10(void) { return 0; }
extern "C" int func_80073FDC(void) { return 0; }
extern "C" int func_80073FE4(void) { return 0; }

extern "C" void func_8006A878(uint8_t *self) {
    func_8007B9F8(W(MGR + 0x2D894), self + 0xC10);
}

extern "C" void func_8006CF38(uint8_t *self) {
    func_8007B9F8(W(MGR + 0x2D894), self + 0xDC);
}

extern "C" int func_8006977C(uint8_t *self) {
    return func_8000C314(self + 4, (const char *)0x800F5C94u);
}

extern "C" void func_800697A8(uint8_t *self) {
    uint32_t rec = W(self + 0x14);
    for (uint8_t i = 0; (int)i != (int)W(self + 8); i++, rec += 0x20) {
        W(self + 0x18 + i * 4) = W(rec + 4);
        W(self + 0x28 + i * 4) = 0;
    }
}
