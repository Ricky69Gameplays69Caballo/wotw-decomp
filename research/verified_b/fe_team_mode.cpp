// Front-end team setup screen: cycle the team mode (0x80020BB4). Buttons 7 / 8 step the mode +0xAC forwards /
// backwards through 0 (every player his own team), 1 (two teams) and 2 (two teams, players keep their own pads),
// then reset the four type panels (+0x2E9C + i * 0x90, type byte +0x8C) from the connected pads and the four team
// panels (+0x330C + i * 0x90, team byte +0x8C), set the title text and refresh the screen.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
int func_800066C8(uint32_t pads, int pad);                             // pad connected
void func_80010844(uint8_t *label, int text);
void func_8001FC80(uint8_t *self);
}

static void reset_types(uint8_t *self, uint32_t pads) {
    for (int i = 0; i <= 3; i++) {
        uint8_t *panel = self + 0x2E9C + i * 0x90;
        if (func_800066C8(pads, i) != 0) {
            func_80010844(panel, 0xB4);
            B(self + 0x2F28 + i * 0x90) = 0;
        } else {
            func_80010844(panel, 0x76);
            B(self + 0x2F28 + i * 0x90) = 1;
        }
    }
}

static void two_teams(uint8_t *self) {
    static const uint8_t text[4] = {0xBA, 0xBA, 0xBB, 0xBB};
    for (int k = 0; k < 4; k++) {
        func_80010844(self + 0x330C + k * 0x90, text[k]);
        B(self + 0x3398 + k * 0x90) = k >> 1;
    }
    static const uint8_t text2[4] = {0xBE, 0xBE, 0xBF, 0xBF};
    for (int k = 0; k < 4; k++)
        func_80010844(self + 0x330C + k * 0x90, text2[k]);
}

extern "C" void func_80020BB4(uint8_t *self, int p) {
    uint32_t pads = W(MGR + 0x4FC);
    if (func_8000650C(pads, 7, p) == 0 && func_8000650C(pads, 8, p) == 0)
        return;
    if (func_8000650C(pads, 7, p) != 0) {
        int m = B(self + 0xAC) + 1;
        B(self + 0xAC) = m;
        if ((int8_t)m > 2)
            B(self + 0xAC) = 0;
    } else {
        int m = B(self + 0xAC) - 1;
        B(self + 0xAC) = m;
        if (m & 0x80)
            B(self + 0xAC) = 2;
    }
    switch ((int8_t)B(self + 0xAC)) {
    case 0:
        reset_types(self, pads);
        for (int k = 0; k < 4; k++) {
            func_80010844(self + 0x330C + k * 0x90, 0xBA + k);
            B(self + 0x3398 + k * 0x90) = k;
        }
        for (int k = 0; k < 4; k++)
            func_80010844(self + 0x330C + k * 0x90, 0xBE + k);
        func_80010844(self + 0x20, 0xAE);
        break;
    case 1:
        reset_types(self, pads);
        two_teams(self);
        func_80010844(self + 0x20, 0x77);
        break;
    case 2:
        for (int i = 0; i <= 3; i++) {
            uint8_t *panel = self + 0x2E9C + i * 0x90;
            if (func_800066C8(pads, i) != 0) {
                func_80010844(panel, 0xB5 + i);
                B(self + 0x2F28 + i * 0x90) = 3 + i;
            } else {
                func_80010844(panel, 0x76);
                B(self + 0x2F28 + i * 0x90) = 1;
            }
        }
        two_teams(self);
        func_80010844(self + 0x20, 0x23);
        break;
    }
    func_8001FC80(self);
}
