// Front-end team setup screen: change the panel under player p's cursor (column W(+0x641C + p * 4)).
// 0x80021178 steps the panel type (+0x2F28 + k * 0x90): in the normal modes 0 human / 1 CPU / 2 off (human only
// while the panel's pad is connected); in the own-pad mode 1 CPU or 3 + n "pad n", skipping the panel's own pad
// when it is disconnected and stopping at player p's pad. 0x80021604 steps the panel's team (+0x3398 + k * 0x90)
// through 0..3 (0..1 in the own-pad mode).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define COL(p) W(self + 0x641C + (p) * 4)
#define TYPE B(self + 0x2F28 + COL(p) * 0x90)
#define TEAM B(self + 0x3398 + COL(p) * 0x90)

extern "C" {
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
int func_800066C8(uint32_t pads, int pad);                             // pad connected
void func_80010844(uint8_t *label, int text);
void func_8001FC80(uint8_t *self);
}

extern "C" void func_80021178(uint8_t *self, int p) {
    uint32_t pads = W(MGR + 0x4FC);
    if (func_8000650C(pads, 7, p) == 0 && func_8000650C(pads, 8, p) == 0)
        return;
    uint8_t mode = B(self + 0xAC);
    if (mode <= 1) {
        if (func_8000650C(pads, 7, p) != 0) {
            TYPE = TYPE + 1;
            if ((int8_t)TYPE > 2)
                TYPE = func_800066C8(pads, COL(p)) == 0 ? 1 : 0;
        } else {
            TYPE = TYPE - 1;
            if (func_800066C8(pads, COL(p)) == 0 && TYPE == 0)
                TYPE = 2;
            if (TYPE & 0x80)
                TYPE = 2;
        }
    } else if ((int8_t)mode == 2) {
        int own = p + 3;
        if (func_8000650C(pads, 7, p) != 0) {
            TYPE = TYPE + 1;
            if (func_800066C8(pads, COL(p)) == 0 && (int8_t)TYPE == (int)COL(p) + 3)
                TYPE = TYPE + 1;
            for (;;) {
                int t = (int8_t)TYPE;
                if (t == own || t == (int)COL(p) + 3 || t == 1)
                    break;
                TYPE = TYPE + 1;
                if (func_800066C8(pads, COL(p)) == 0 && (int8_t)TYPE == (int)COL(p) + 3)
                    TYPE = TYPE + 1;
            }
            if ((int8_t)TYPE > 6)
                TYPE = 1;
        } else {
            TYPE = TYPE - 1;
            if (func_800066C8(pads, COL(p)) == 0 && (int8_t)TYPE == (int)COL(p) + 3)
                TYPE = TYPE - 1;
            for (;;) {
                int t = (int8_t)TYPE;
                if (t == own || t == (int)COL(p) + 3 || t == 1)
                    break;
                TYPE = TYPE - 1;
                if (func_800066C8(pads, COL(p)) == 0 && (int8_t)TYPE == (int)COL(p) + 3)
                    TYPE = TYPE - 1;
            }
            if ((int8_t)TYPE <= 0) {
                if (func_800066C8(pads, COL(p)) != 0 && p < (int)COL(p))
                    TYPE = B(self + 0x641C + p * 4 + 3) + 3;
                else
                    TYPE = own;
            }
        }
    }
    uint8_t *panel = self + 0x2E9C + COL(p) * 0x90;
    switch ((int8_t)TYPE) {
    case 0: func_80010844(panel, 0xB4); break;
    case 1: func_80010844(panel, 0x76); break;
    case 2: func_80010844(panel, 0xB9); break;
    case 3: func_80010844(panel, 0xB5); break;
    case 4: func_80010844(panel, 0xB6); break;
    case 5: func_80010844(panel, 0xB7); break;
    case 6: func_80010844(panel, 0xB8); break;
    }
}

extern "C" void func_80021604(uint8_t *self, int p) {
    uint32_t pads = W(MGR + 0x4FC);
    if (func_8000650C(pads, 7, p) == 0 && func_8000650C(pads, 8, p) == 0)
        return;
    uint8_t mode = B(self + 0xAC);
    if (mode <= 1) {
        if (func_8000650C(pads, 7, p) != 0) {
            TEAM = TEAM + 1;
            if ((int8_t)TEAM > 3)
                TEAM = 0;
        } else {
            TEAM = TEAM - 1;
            if (TEAM & 0x80)
                TEAM = 3;
        }
    } else if ((int8_t)mode == 2) {
        if (func_8000650C(pads, 7, p) != 0) {
            TEAM = TEAM + 1;
            if ((int8_t)TEAM > 1)
                TEAM = 0;
        } else {
            TEAM = TEAM - 1;
            if (TEAM & 0x80)
                TEAM = 1;
        }
    }
    uint8_t *panel = self + 0x330C + COL(p) * 0x90;
    switch ((int8_t)TEAM) {
    case 0: func_80010844(panel, 0xBE); break;
    case 1: func_80010844(panel, 0xBF); break;
    case 2: func_80010844(panel, 0xC0); break;
    case 3: func_80010844(panel, 0xC1); break;
    }
    func_8001FC80(self);
}
