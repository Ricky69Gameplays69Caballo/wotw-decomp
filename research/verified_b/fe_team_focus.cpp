// Front-end team setup screen, focused control per player (W(self + p * 4)): marker placement (0x800204AC) and
// confirm dispatch (0x80020978). Players' markers sit at the four corners of the focused control (p0 top-left,
// p1 top-right, p2 bottom-left, p3 bottom-right; positions +0x61D8 / +0x61DC + p * 0xA0). The controls fall into
// groups: title +0x20, character slots (+0x8AC + k * 0x8F0), type panels (+0x2E9C + k * 0x90), team panels
// (+0x330C + k * 0x90), colour pickers (+0x377C + k * 0x2BC), name boxes (+0x426C + k * 0x740) and "back" +0x13C.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define L(off) F(0x80173D00u + (off))
#define K(off) F(0x800F2000u + (off))

extern "C" {
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_8007AAAC(uint32_t bank, int sound);
void func_80020BB4(uint8_t *self, int p);
void func_8002103C(uint8_t *self, int p);
void func_80021178(uint8_t *self, int p);
void func_80021604(uint8_t *self, int p);
void func_80021850(uint8_t *self, int p);
void func_8002195C(uint8_t *self, int p);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline int in_group(uint8_t *self, uint32_t ctrl, uint32_t first, uint32_t step) {
    for (int k = 0; k < 4; k++)
        if (ctrl == (uint32_t)(self + first + k * step))
            return 1;
    return 0;
}

extern "C" void func_800204AC(uint8_t *self, int p) {
    int dx = 0, dy = 0;
    switch (p) {
    case 0: dx = -1; dy = -1; break;
    case 1: dx = 1; dy = -1; break;
    case 2: dx = -1; dy = 1; break;
    case 3: dx = 1; dy = 1; break;
    }
    uint32_t ctrl = W(self + p * 4);
    uint8_t *mx = self + 0x61D8 + p * 0xA0, *my = self + 0x61DC + p * 0xA0;
    float fx = (float)dx, fy = (float)dy;
    if (ctrl == (uint32_t)(self + 0x20)) {
        F(mx) = fmadds(fx, K(0x348), F(self + 0x5C));
        float y = fmadds(fy, K(0x34C), F(self + 0x60));
        F(my) = y;
        F(my) = y + ((H(ctrl + 0x7C) & 2) ? L(0x64) : K(0x350));
    } else if (in_group(self, ctrl, 0x8AC, 0x8F0) || in_group(self, ctrl, 0x426C, 0x740)) {
        F(mx) = fmadds(fx, K(0x354), F(W(self + p * 4) + 0x3C));
        F(my) = fmadds(fy, K(0x358), F(W(self + p * 4) + 0x40));
    } else if (in_group(self, ctrl, 0x2E9C, 0x90) || in_group(self, ctrl, 0x330C, 0x90)) {
        float size = in_group(self, ctrl, 0x2E9C, 0x90) ? L(0x6C) : L(0x70);
        F(mx) = fmadds(fx, K(0x348), F(W(self + p * 4) + 0x3C));
        float y = fmadds(fy, K(0x34C), F(W(self + p * 4) + 0x40));
        F(my) = fmadds(size, K(0x35C), y);
    } else if (in_group(self, ctrl, 0x377C, 0x2BC)) {
        F(mx) = fmadds(fx, K(0x348), F(W(self + p * 4) + 0x3C));
        F(my) = fmadds(fy, K(0x34C), F(W(self + p * 4) + 0x40));
        F(mx) = F(mx) + K(0x360);
    } else if (ctrl == (uint32_t)(self + 0x13C)) {
        F(mx) = fmadds(fx, K(0x364), F(self + 0x178));
        F(my) = fmadds(fy, K(0x34C), F(self + 0x17C)) + K(0x350);
    }
}

extern "C" int func_80020978(uint8_t *self, int p) {
    if (func_8000650C(W(MGR + 0x4FC), 7, p) == 0 && func_8000650C(W(MGR + 0x4FC), 8, p) == 0)
        return 0xB;
    uint32_t ctrl = W(self + p * 4);
    if (ctrl == (uint32_t)(self + 0x20)) {
        func_8007AAAC(W(MGR + 0x2D894), 0x13);
        func_80020BB4(self, p);
    } else if (in_group(self, ctrl, 0x8AC, 0x8F0)) {
        func_8002103C(self, p);
    } else if (in_group(self, ctrl, 0x2E9C, 0x90)) {
        func_8007AAAC(W(MGR + 0x2D894), 0x13);
        func_80021178(self, p);
    } else if (in_group(self, ctrl, 0x330C, 0x90)) {
        func_8007AAAC(W(MGR + 0x2D894), 0x13);
        func_80021604(self, p);
    } else if (in_group(self, ctrl, 0x377C, 0x2BC)) {
        func_80021850(self, p);
    } else if (in_group(self, ctrl, 0x426C, 0x740)) {
        func_8002195C(self, p);
    } else if (ctrl == (uint32_t)(self + 0x13C)) {
        func_8007AAAC(W(MGR + 0x2D894), 1);
        return 4;
    }
    return 0xB;
}
