// Front-end title render (0x80027F18): draws the base screen (0x800143B4) and, while +0x20 is set, the title text
// (0x80027F58).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_800143B4(void *self);
void func_80027F58(void *self);

void func_80027F18(uint8_t *self) {
    func_800143B4(self);
    if (W((uint32_t)self + 0x20) != 0)
        func_80027F58(self);
}
}
