// GameCube pad subclass, per-frame half (CONT_Main, 0x80006CB0..0x800074A8): the update (reads the channel's PADStatus
// at 0x80246700 into the button words +0xCC / +0xCE, analogue triggers as digital bits 0x2000 / 0x4000, sticks and
// triggers +0xE8..+0xED, optional stick-as-dpad), connection state and controller type detection (0x800926E4),
// the reset, press / hold / down / release tests on mapped buttons, analogue values for mapped axes, the rumble
// controls and the rumble state machine (pulse width from strength +0x17C, timed bursts, PADControlMotor
// 0x80099FF0), and the PAD library init (0x80099F24 / 0x800999C0).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define UH(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SB(a) (*(volatile int8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define D(a) (*(volatile double *)(uint32_t)(a))
#define FPS W(0x800FC960u)
#define PAD_STATUS 0x80246700u

static inline void vcall0(uint32_t p, uint32_t slot) {
    uint32_t vt = W(p + 0xE4);
    ((void (*)(uint32_t))W(vt + slot + 4))(p + H(vt + slot));
}

extern "C" {
uint32_t func_800926E4(int chan);
void func_80099FF0(int chan, int cmd);
void func_80099F24(void *table);
void func_800999C0(uint32_t mask);

void func_80006CB0(uint8_t *pad) {
    uint32_t p = (uint32_t)pad;
    vcall0(p, 0x20);
    vcall0(p, 0x28);
    uint32_t type = W(p + 0xD4);
    if (type == 0 || type == 8) {
        vcall0(p, 0x30);
        return;
    }
    UH(p + 0xCE) = UH(p + 0xCC);
    if (W(p + 0xD0) == 2) {
        UH(p + 0xCC) = 0;
        uint32_t e = PAD_STATUS + W(p) * 0xC;
        uint16_t b = UH(e) & 0x1FFF;
        UH(p + 0xCC) = b;
        if (B(e + 6) > 0x20)
            UH(p + 0xCC) = b | 0x2000;
        e = PAD_STATUS + W(p) * 0xC;
        if (B(e + 7) > 0x20)
            UH(p + 0xCC) = UH(p + 0xCC) | 0x4000;
        e = PAD_STATUS + W(p) * 0xC;
        B(p + 0xE8) = B(e + 6);
        B(p + 0xE9) = B(e + 7);
        B(p + 0xEA) = B(e + 2);
        B(p + 0xEB) = B(e + 3);
        B(p + 0xEC) = B(e + 4);
        B(p + 0xED) = B(e + 5);
    }
    if (W(p + 0xC4) != 0 || W(p + 0xC8) != 0) {
        int8_t x = SB(p + 0xEA);
        if (x < -0x2A)
            UH(p + 0xCC) = UH(p + 0xCC) | 1;
        else if (x > 0x2A)
            UH(p + 0xCC) = UH(p + 0xCC) | 2;
        int8_t y = SB(p + 0xEB);
        if (y < -0x2A)
            UH(p + 0xCC) = UH(p + 0xCC) | 4;
        else if (y > 0x2A)
            UH(p + 0xCC) = UH(p + 0xCC) | 8;
    }
    vcall0(p, 0x98);
}

void func_80006E78(uint8_t *pad) {
    uint32_t p = (uint32_t)pad;
    int8_t err = SB(PAD_STATUS + W(p) * 0xC + 0xA);
    if (err == -2 || err == -3) {
        W(p + 0xD0) = 1;
    } else if (err == 0) {
        W(p + 0xD0) = 2;
    } else {
        W(p + 0xD4) = 0;
        W(p + 0xD0) = 0;
    }
}

void func_80006EE0(uint8_t *pad) {
    uint32_t p = (uint32_t)pad;
    int state = W(p + 0xD0);
    if (state == 1)
        return;
    if (state == 0) {
        W(p + 0xD4) = state;
    } else if (state == 2) {
        uint32_t t = func_800926E4(W(p));
        if (t & 0x09000000u)
            W(p + 0xD4) = state;
        else
            W(p + 0xD4) = (t & 0x8B100000u) ? 4 : 8;
    } else {
        W(p + 0xD4) = 0;
    }
}

void func_80006F60(uint8_t *pad) {
    uint32_t p = (uint32_t)pad;
    UH(p + 0xCC) = 0;
    UH(p + 0xCE) = 0;
    B(p + 0xE9) = 0;
    B(p + 0xE8) = 0;
    for (int k = 0; k < 4; k++)
        B(p + 0xED - k) = 0;
    B(p + 0x17C) = 0;
    W(p + 0x170) = 0;
    W(p + 0x174) = 0;
    W(p + 0x16C) = 0;
    W(p + 0x178) = 0;
}

int func_80006FC0(uint8_t *pad, int b) {
    uint32_t p = (uint32_t)pad;
    if (b > 0x1D)
        return 0;
    uint32_t m = UH(p + 4 + b * 2);
    return (UH(p + 0xCC) & m) && (m & ~(uint32_t)UH(p + 0xCE)) ? 1 : 0;
}

int func_80007000(uint8_t *pad, int b) {
    uint32_t p = (uint32_t)pad;
    if (b > 0x1D)
        return 0;
    uint32_t m = UH(p + 4 + b * 2);
    return (UH(p + 0xCC) & m) && (UH(p + 0xCE) & m) ? 1 : 0;
}

int func_80007040(uint8_t *pad, int b) {
    uint32_t p = (uint32_t)pad;
    if (b > 0x1D)
        return 0;
    return (UH(p + 0xCC) & UH(p + 4 + b * 2)) ? 1 : 0;
}

int func_80007078(uint8_t *pad, int b) {
    uint32_t p = (uint32_t)pad;
    if (b > 0x1D)
        return 0;
    uint32_t m = UH(p + 4 + b * 2);
    return (m & ~(uint32_t)UH(p + 0xCC)) && (UH(p + 0xCE) & m) ? 1 : 0;
}

float func_800070B8(uint8_t *pad, int b) {
    uint32_t p = (uint32_t)pad;
    float zero = F(0x800EECDCu);
    if (b > 0x1D)
        return zero;
    int axis = W(p + 0xF0 + b * 4);
    if (axis != -1) {
        float v = zero;
        if (axis >= 0) {
            if (axis <= 1)
                v = __builtin_fabsf((float)SB(p + 0xEA + axis)) / F(0x800EECE8u);
            else if (axis <= 3)
                v = __builtin_fabsf((float)SB(p + 0xEA + axis)) / F(0x800EECECu);
        }
        if (!((float)SB(p + 0xEA + axis) > F(0x800EECDCu)))
            v = -v;
        return v;
    }
    int trig = W(p + 0x40 + b * 4);
    if (trig == -1)
        return zero;
    return (float)(int)B(p + 0xE8 + trig) / F(0x800EECF0u);
}

void func_800071F8(uint8_t *pad, int on) {
    uint32_t p = (uint32_t)pad;
    if (W(p + 0xBC) != 0 && on == 0)
        W(p + 0x174) = 2;
    W(p + 0xBC) = on;
}

void func_8000721C(uint8_t *pad, uint32_t v) {
    W((uint32_t)pad + 0x178) = v;
}

void func_80007224(uint8_t *pad) {
    W((uint32_t)pad + 0x178) = W((uint32_t)pad + 0x178) ^ 1;
}

void func_80007234(uint8_t *pad, uint8_t v) {
    B((uint32_t)pad + 0x17C) = v;
}

void func_8000723C(uint8_t *pad) {
    uint32_t p = (uint32_t)pad;
    if (W(p + 0xBC) == 0) {
        W(p + 0x174) = 2;
    } else {
        uint8_t lvl = B(p + 0x17C);
        W(p + 0x174) = 0;
        if (lvl != 0) {
            float k = F(0x800EED00u);
            float x = (k - (float)(int)lvl) / k;
            float f;
            __asm__("fmadds %0, %1, %2, %3" : "=f"(f) : "f"(x), "f"(F(0x800EECF4u)), "f"(F(0x800EED04u)));
            uint32_t n;
            double big = D(0x800EED08u);
            if ((double)f >= big)
                n = (uint32_t)(int)((double)f - big) ^ 0x80000000u;
            else
                n = (uint32_t)(int)f;
            W(p + 0x174) = W(p + 0x16C) >= n ? 1 : 0;
        }
        if (W(p + 0x178) != 0) {
            if (W(p + 0x16C) > 1)
                W(p + 0x174) = 1;
            else if (W(p + 0x174) != 1)
                W(p + 0x174) = 0;
        }
        uint32_t fps = FPS;
        int on_frames = fps * 7, off_frames = fps * 5;
        if (B(p + 0x17C) != 0 || W(p + 0x178) != 0) {
            int t = W(p + 0xDC);
            if (t <= on_frames) {
                W(p + 0xDC) = t + 1;
                W(p + 0xE0) = 0;
            } else if ((int)W(p + 0xE0) <= off_frames) {
                B(p + 0x17C) = 0;
                W(p + 0x178) = 0;
                W(p + 0x174) = 2;
            }
        }
        if ((int)W(p + 0xDC) > on_frames)
            W(p + 0xE0) = W(p + 0xE0) + 1;
        if (B(p + 0x17C) == 0 && W(p + 0x178) == 0) {
            if ((int)W(p + 0xDC) <= on_frames || (int)W(p + 0xE0) > off_frames)
                W(p + 0xDC) = 0;
        }
    }
    uint32_t st = W(p + 0x174);
    if (st == 1) {
        if (W(p + 0x170) != 1)
            func_80099FF0(W(p), 1);
        W(p + 0x16C) = 0;
    } else if (st == 2) {
        if (W(p + 0x170) != 2)
            func_80099FF0(W(p), 2);
        else
            W(p + 0x174) = 0;
    } else if (st == 0) {
        func_80099FF0(W(p), 0);
    }
    uint32_t c = W(p + 0x16C) + 1;
    uint32_t s = W(p + 0x174);
    W(p + 0x16C) = c;
    W(p + 0x170) = s;
}

void func_800074A8(void) {
    uint32_t table[4];
    volatile uint32_t *T = table;
    T[0] = W(0x800EED10u);
    T[1] = W(0x800EED14u);
    T[2] = W(0x800EED18u);
    T[3] = W(0x800EED1Cu);
    func_80099F24(table);
    func_800999C0(0xF0000000u);
}
}
