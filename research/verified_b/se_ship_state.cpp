// Ship special event state step (0x80073F58). While the event is not finished (+0xBB4) it advances the ship through
// func_80073A40 by its phase (+0xBC0): phases 1 and 3 always step forward, phase 2 steps back while the hold flag
// (+0xBAC) is set, phase 4 steps back.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))

extern "C" void func_80073A40(uint8_t *self, int forward);

extern "C" void func_80073F58(uint8_t *self) {
    if (W(self + 0xBB4) != 0)
        return;
    switch (B(self + 0xBC0)) {
    case 2:
        if (W(self + 0xBAC) != 0) {
            func_80073A40(self, 0);
            break;
        }
        // fall through
    case 1:
    case 3:
        func_80073A40(self, 1);
        break;
    case 4:
        func_80073A40(self, 0);
        break;
    }
}
