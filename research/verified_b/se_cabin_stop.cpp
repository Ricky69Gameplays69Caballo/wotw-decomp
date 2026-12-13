// Cabin special event stop (0x8006A14C): frees every pushed player, resets the event state, releases its camera
// effects and the camera shake, kills all particles and stops the looping sound if it is still playing.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define NONE 0xC7

extern "C" {
void func_8003BBE0(uint32_t player);
void func_8002B37C(uint32_t camera, int effect);
void func_8002AB4C(uint32_t camera);
int func_8007B98C(uint32_t bank, uint8_t *handles);
void func_8007B9D4(uint32_t bank, uint8_t *handles);
}

extern "C" void func_8006A14C(uint8_t *self) {
    for (uint8_t p = 0; (int)p != (int)B(MGR + 0x2D874); p++)
        if (W(MGR + p * 0xB400 + 0xB8A8) != 0)
            func_8003BBE0(MGR + p * 0xB400 + 0xE5C);
    B(self + 0x1C14) = 0;
    W(self + 0x2E8) = 1;
    W(self + 0x2EC) = 0;
    for (int k = 0; k < 2; k++) {
        uint8_t effect = B(self + 0x310 + k);
        if (effect != NONE) {
            func_8002B37C(W(MGR + 0x2D878), effect);
            B(self + 0x310 + k) = NONE;
        }
    }
    func_8002AB4C(W(MGR + 0x2D878));
    for (uint8_t s = 0; s <= 3; s++)
        for (uint8_t k = 0; k != 5; k++)
            W(self + 0xCD8 + s * 0x3FC + k * 0xCC) = 0;
    if (W(self + 0xC0C) != 0) {
        W(self + 0xC0C) = 0;
        if (func_8007B98C(W(MGR + 0x2D894), self + 0xC10) != 0)
            func_8007B9D4(W(MGR + 0x2D894), self + 0xC10);
    }
}
