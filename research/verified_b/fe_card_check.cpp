// Front-end memory-card check screen (0x80018578 init, 0x800188B0 update). The screen shows a status line (+0x34),
// two prompts (+0x1D8 / +0x268), and four choice buttons (+0x2F8 / +0x388 / +0x418 / +0x4A8, visibility words at
// +0x21C.. +0x4F0), registered with the screen's vtable (+0x1C: add +0x38, previous +0x40, next +0x48, focus +0x50).
// The update runs the card state machine (+0x28) on the card slot (+0x20, ready when byte +3 is 0xFF) once per
// pad: probe / mount (0, 1), not-formatted / damaged prompts (2, 7, 11, 12, 14, 16), create / load / save steps
// (3, 4, 5, 6, 8, 13, 15), error message (9, text id +0x30) and the saved banner (10), using the frame counter +0x2C
// and the global save flags 0x801A5B2C / 0x801A5B30. Leaving returns the remembered next screen (+0x538).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define UH(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F0000u + (off))
#define FPS W(0x800FC960u)
#define SAVE_BUSY W(0x801A5B2Cu)
#define SAVE_OK W(0x801A5B30u)

extern "C" {
void func_80010E74(uint32_t w, float scale);
void func_8001084C(uint32_t w, int align);
void func_8001083C(uint32_t w, int id);
int func_80015994(uint32_t fe);
int func_8000650C(uint32_t pads, int button, int pad);
void func_8007AAAC(uint32_t snd, int id);
void func_8008BCF8(int a, int b, int c);
int func_800077D4(uint32_t card, int a, int b);
int func_800077F0(uint32_t card, int a, int b);
int func_8000781C(uint32_t card, int a, int b);
int func_80007838(uint32_t card, int a, int b);
int func_80007854(uint32_t card, int a, int b);
int func_80007870(uint32_t card, int a, int b);
int func_8000788C(uint32_t card, int a, int b);
int func_800078A8(uint32_t card, int a, int b);
int func_800078C4(uint32_t card, int a, int b);
int func_800078E0(uint32_t card, int a, int b, int op);

static inline void add_widget(uint32_t s, uint32_t w) {
    uint32_t vt = W(s + 0x1C);
    ((void (*)(uint32_t, uint32_t))W(vt + 0x3C))(s + H(vt + 0x38), w);
}

static inline void nav(uint32_t s, uint32_t slot, int pad) {
    uint32_t vt = W(s + 0x1C);
    ((void (*)(uint32_t, int))W(vt + slot + 4))(s + H(vt + slot), (uint8_t)pad);
}

static inline void focus_all(uint32_t s, uint32_t w) {
    for (int k = 0; k < 4; k++) {
        uint32_t vt = W(s + 0x1C);
        ((void (*)(uint32_t, uint32_t, int))W(vt + 0x54))(s + H(vt + 0x50), w, k);
    }
}

static inline void snd(int id) {
    func_8007AAAC(W(MGR + 0x2D894), id);
}

void func_80018578(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    float one = K(0x20F4);
    W(s + 0x28) = 0;
    W(s + 0x53C) = 0;
    W(s + 0x2C) = 0;
    F(s + 0x70) = one;
    F(s + 0x74) = K(0x20F8);
    func_80010E74(s + 0x34, K(0x20FC));
    func_8001084C(s + 0x34, 1);
    func_8001083C(s + 0x34, 0x24);
    func_8001083C(s + 0x1D8, 0x2E);
    func_8001083C(s + 0x268, 0x2F);
    func_8001083C(s + 0x2F8, 0xF8);
    func_8001083C(s + 0x388, 0xF6);
    func_8001083C(s + 0x418, 0xF9);
    func_8001083C(s + 0x4A8, 0xF5);
    float a = K(0x2100), d = K(0x210C), b = K(0x2104), c = K(0x2108), e = K(0x2110);
    F(s + 0x334) = one;
    F(s + 0x4E4) = one;
    F(s + 0x3C4) = one;
    F(s + 0x454) = one;
    F(s + 0x3C8) = b;
    F(s + 0x4E8) = c;
    F(s + 0x458) = d;
    F(s + 0x214) = e;
    F(s + 0x2A4) = a;
    F(s + 0x2A8) = a;
    F(s + 0x218) = a;
    F(s + 0x338) = d;
    static const uint16_t scaled[] = {0x1D8, 0x268, 0x388, 0x4A8, 0x2F8, 0x418};
    for (int k = 0; k < 6; k++)
        func_80010E74(s + scaled[k], K(0x20FC));
    static const uint16_t hidden[] = {0x21C, 0x2AC, 0x33C, 0x3CC, 0x45C, 0x4EC};
    for (int k = 0; k < 6; k++)
        W(s + hidden[k]) = 0;
    static const uint16_t aligned[] = {0x1D8, 0x268, 0x2F8, 0x388, 0x418, 0x4A8};
    for (int k = 0; k < 6; k++)
        func_8001084C(s + aligned[k], 1);
    static const uint16_t added[] = {0x34, 0x1D8, 0x268, 0x2F8, 0x418, 0x388, 0x4A8};
    for (int k = 0; k < 7; k++)
        add_widget(s, s + added[k]);
    W(s + 0x4F0) = 0;
    W(s + 0x340) = 0;
    W(s + 0x3D0) = 0;
    W(s + 0x460) = 0;
    focus_all(s, s + 0x268);
}

static inline uint32_t leave(uint32_t s) {
    W(W(MGR + 0x518) + 0x5D4) = 0;
    W(s + 0x53C) = 0;
    W(s + 0x28) = 0;
    func_8001083C(s + 0x34, 0x24);
    func_8001083C(s + 0xC0, 0x24);
    func_8001083C(s + 0x14C, 0x24);
    return W(s + 0x538);
}

static inline void show_choices(uint32_t s, uint32_t extra) {
    W(s + 0x2B0) = 0;
    W(s + 0x220) = 0;
    W(s + 0x4F0) = 1;
    W(s + 0x3D0) = 1;
    if (extra)
        W(s + extra) = 1;
    focus_all(s, s + 0x4A8);
}

static inline void hide_choices(uint32_t s) {
    W(s + 0x2B0) = 1;
    W(s + 0x220) = 1;
    W(s + 0x4F0) = 0;
    W(s + 0x3D0) = 0;
    W(s + 0x4EC) = 0;
    W(s + 0x3CC) = 0;
}

uint32_t func_800188B0(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    func_8001083C(s + 0x34, 0x24);
    if (func_80015994(W(MGR + 0x518)) != 0)
        return 0x11;
    if (W(s + 0x53C) == 0) {
        W(s + 0x53C) = 1;
        W(s + 0x538) = W(W(MGR + 0x518) + 0x5E0);
    }
    for (int p = 0; p <= 3; p++) {
        uint32_t pads = W(s + 0x24);
        switch (W(s + 0x28)) {
        case 0: {
            func_8001083C(s + 0x34, 0xFA);
            uint32_t c = W(s + 0x20);
            if (B(c + 3) != 0xFF)
                break;
            uint32_t t = W(s + 0x2C) + 1;
            W(s + 0x2C) = t;
            if (t >= FPS + FPS) {
                func_800078E0(c, 0, 0, 0);
                W(s + 0x2C) = 0;
                W(s + 0x28) = 1;
            }
            break;
        }
        case 1: {
            func_8001083C(s + 0x34, 0xFA);
            uint32_t c = W(s + 0x20);
            if (B(c + 3) != 0xFF)
                break;
            if (func_800077D4(c, 0, 0) != 0) {
                if (func_80007838(W(s + 0x20), 0, 0) != 0) {
                    W(s + 0x3D0) = 1;
                    W(s + 0x220) = 0;
                    W(s + 0x2B0) = 0;
                    W(s + 0x4F0) = 1;
                    focus_all(s, s + 0x4A8);
                    W(s + 0x28) = 0xE;
                } else {
                    W(s + 0x28) = 3;
                }
            } else {
                W(s + 0x28) = func_800078A8(W(s + 0x20), 0, 0) ? 0x10 : 2;
                W(s + 0x220) = 0;
                W(s + 0x2B0) = 0;
                W(s + 0x4F0) = 1;
                W(s + 0x3D0) = 1;
                focus_all(s, s + 0x4A8);
            }
            break;
        }
        case 2:
        case 0xE:
            func_8001083C(s + 0x34, W(s + 0x28) == 2 ? 0xFC : 0xE6);
            W(s + 0x4EC) = 1;
            W(s + 0x3CC) = 1;
            if (func_8000650C(pads, 6, p))
                nav(s, 0x40, p);
            if (func_8000650C(W(s + 0x24), 5, p))
                nav(s, 0x48, p);
            if (func_8000650C(W(s + 0x24), 1, p)) {
                snd(0x13);
                hide_choices(s);
                if (W(s) == s + 0x4A8) {
                    W(s + 0x28) = 0;
                    break;
                }
                focus_all(s, s + 0x268);
                return leave(s);
            }
            break;
        case 3:
            func_8001083C(s + 0x34, 0xFA);
            if (func_800077F0(W(s + 0x20), 0, 0) != 0) {
                W(s + 0x28) = 5;
            } else {
                show_choices(s, 0x340);
                W(s + 0x28) = 0xB;
            }
            break;
        case 4: {
            func_8001083C(s + 0x34, 0xFA);
            int r = func_8000788C(W(s + 0x20), 0, 0);
            if (r != 0) {
                W(s + 0x28) = 9;
            } else if (func_80007854(W(s + 0x20), 0, 0) == 0) {
                W(s + 0x28) = 6;
            } else if (func_800078E0(W(s + 0x20), 0, 0, 4) != 0) {
                SAVE_BUSY = r;
                W(s + 0x28) = 8;
            }
            break;
        }
        case 5:
            if (func_80007870(W(s + 0x20), 0, 0) != 0) {
                W(s + 0x28) = 4;
            } else {
                show_choices(s, 0x460);
                UH(s + 0x30) = 0xE9;
                W(s + 0x28) = 9;
            }
            break;
        case 6:
            func_8001083C(s + 0x34, 0xFA);
            if (func_800077F0(W(s + 0x20), 0, 0) == 0) {
                show_choices(s, 0x340);
                W(s + 0x28) = 0xB;
            } else if (func_800078E0(W(s + 0x20), 0, 0, 3) != 0) {
                SAVE_BUSY = 0;
                W(s + 0x28) = 8;
            } else {
                UH(s + 0x30) = 0x101;
                W(s + 0x28) = 9;
            }
            break;
        case 7:
        case 0xC:
            func_8001083C(s + 0x34, W(s + 0x28) == 7 ? 0x106 : 0xFF);
            W(s + 0x2AC) = 1;
            W(s + 0x21C) = 1;
            if (func_8000650C(pads, 4, p))
                nav(s, 0x40, p);
            if (func_8000650C(W(s + 0x24), 3, p))
                nav(s, 0x48, p);
            if (func_8000650C(W(s + 0x24), 1, p)) {
                int st = W(s + 0x28);
                snd(0x13);
                W(s + 0x2AC) = 0;
                W(s + 0x21C) = 0;
                if (st == 7) {
                    if (W(s) == s + 0x268) {
                        focus_all(s, s + 0x268);
                        return leave(s);
                    }
                    func_8008BCF8(1, 0, 1);
                } else {
                    focus_all(s, s + 0x268);
                    if (W(s) == s + 0x268)
                        W(s + 0x28) = 0;
                    else
                        W(s + 0x28) = func_800078E0(W(s + 0x20), 0, 0, 1) ? 0xD : 0xE;
                }
            }
            break;
        case 8: {
            func_8001083C(s + 0x34, 0xEE);
            uint32_t c = W(s + 0x20);
            if (B(c + 3) != 0xFF)
                break;
            if (SAVE_BUSY == 0) {
                SAVE_BUSY = 1;
                SAVE_OK = (int)W(c + 0x30) >= 0;
            }
            uint32_t t = W(s + 0x2C) + 1;
            W(s + 0x2C) = t;
            if (t < FPS)
                break;
            W(s + 0x2C) = 0;
            int ok = SAVE_OK;
            if (ok != 0) {
                W(s + 0x28) = 0xA;
                break;
            }
            W(s + 0x220) = ok;
            W(s + 0x2B0) = ok;
            W(s + 0x4F0) = 1;
            W(s + 0x3D0) = 1;
            focus_all(s, s + 0x4A8);
            if (func_800077D4(W(s + 0x20), 0, 0) == 0) {
                W(s + 0x28) = 2;
            } else {
                int r = func_800078C4(W(s + 0x20), 0, 0);
                if (r != 0) {
                    W(s + 0x28) = 9;
                    W(W(MGR + 0x518) + 0x5D4) = ok;
                    UH(s + 0x30) = 0xF3;
                } else {
                    W(s + 0x28) = r;
                }
            }
            break;
        }
        case 9:
            func_8001083C(s + 0x34, UH(s + 0x30));
            W(s + 0x4EC) = 1;
            W(s + 0x3CC) = 1;
            if (func_800078C4(W(s + 0x20), 0, 0) == 0 && func_80007870(W(s + 0x20), 0, 0) == 0)
                W(s + 0x45C) = 1;
            if (func_8000650C(W(s + 0x24), 6, p))
                nav(s, 0x40, p);
            if (func_8000650C(W(s + 0x24), 5, p))
                nav(s, 0x48, p);
            if (func_8000650C(W(s + 0x24), 1, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x45C) = 0;
                W(s + 0x460) = 0;
                W(s + 0x220) = 1;
                W(s + 0x2B0) = 1;
                W(s + 0x4F0) = 0;
                W(s + 0x3D0) = 0;
                W(s + 0x4EC) = 0;
                W(s + 0x3CC) = 0;
                focus_all(s, s + 0x268);
                if (cur == s + 0x418)
                    W(s + 0x28) = 7;
                else if (cur == s + 0x4A8)
                    W(s + 0x28) = 0;
                else
                    return leave(s);
            }
            break;
        case 0xA: {
            func_8001083C(s + 0x34, 0xED);
            uint32_t t = W(s + 0x2C) + 1;
            W(s + 0x2C) = t;
            if (t < FPS * 4)
                break;
            W(s + 0x28) = 0;
            W(s + 0x2C) = 0;
            func_8001083C(s + 0x34, 0x24);
            func_8001083C(s + 0xC0, 0x24);
            func_8001083C(s + 0x14C, 0x24);
            W(W(MGR + 0x518) + 0x5D4) = 1;
            return W(s + 0x538);
        }
        case 0xB:
            func_8001083C(s + 0x34, 0xF1);
            W(s + 0x33C) = 1;
            W(s + 0x4EC) = 1;
            W(s + 0x3CC) = 1;
            if (func_8000650C(W(s + 0x24), 6, p))
                nav(s, 0x40, p);
            if (func_8000650C(W(s + 0x24), 5, p))
                nav(s, 0x48, p);
            if (func_8000650C(W(s + 0x24), 1, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x2B0) = 1;
                W(s + 0x340) = 0;
                W(s + 0x33C) = 0;
                W(s + 0x220) = 1;
                W(s + 0x4F0) = 0;
                W(s + 0x3D0) = 0;
                W(s + 0x4EC) = 0;
                W(s + 0x3CC) = 0;
                if (cur == s + 0x2F8) {
                    focus_all(s, s + 0x268);
                    W(s + 0x28) = 0xC;
                } else if (cur == s + 0x4A8) {
                    W(s + 0x28) = 0;
                } else {
                    return leave(s);
                }
            }
            break;
        case 0xD: {
            func_8001083C(s + 0x34, 0xE5);
            uint32_t c = W(s + 0x20);
            if (B(c + 3) != 0xFF)
                break;
            if (func_8000781C(c, 0, 0) != 0) {
                func_800078E0(W(s + 0x20), 0, 0, 0);
                W(s + 0x28) = 0xF;
            } else {
                show_choices(s, 0);
                W(s + 0x28) = func_800077D4(W(s + 0x20), 0, 0) ? 0xE : 2;
            }
            break;
        }
        case 0xF: {
            func_8001083C(s + 0x34, 0xE8);
            uint32_t c = W(s + 0x20);
            if (B(c + 3) != 0xFF)
                break;
            uint32_t t = W(s + 0x2C) + 1;
            W(s + 0x2C) = t;
            if (t < FPS + FPS)
                break;
            W(s + 0x2C) = 0;
            if (func_800078E0(c, 0, 0, 0) != 0) {
                SAVE_BUSY = 0;
                W(s + 0x28) = 0;
            }
            break;
        }
        case 0x10:
            func_8001083C(s + 0x34, 0x102);
            W(s + 0x4EC) = 1;
            W(s + 0x3CC) = 1;
            if (func_8000650C(W(s + 0x24), 6, p))
                nav(s, 0x40, p);
            if (func_8000650C(W(s + 0x24), 5, p))
                nav(s, 0x48, p);
            if (func_8000650C(W(s + 0x24), 1, p)) {
                hide_choices(s);
                if (W(s) == s + 0x4A8) {
                    snd(0x13);
                    W(s + 0x28) = 0;
                    break;
                }
                focus_all(s, s + 0x268);
                return leave(s);
            }
            break;
        }
    }
    return 0x11;
}
}
