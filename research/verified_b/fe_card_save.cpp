// Front-end save-to-card screen update (0x8001BFD8): the save counterpart of 0x800188B0 on the same widget layout
// (status +0x34, prompts +0x1D8 / +0x268, buttons +0x2F8 / +0x388 / +0x418 / +0x4A8) and card slot (+0x20). States
// (+0x28): 0 / 1 probe and mount, 2 / 3 / 4 / 9 check and create the save file, 5 overwrite prompt, 6 writing
// (flags 0x801A5B3C / 0x801A5B40), 7 error (text +0x30), 8 saved banner, 0xA / 0xB / 0xC / 0xE format flow,
// 0xD / 0xF / 0x12 / 0x13 retry or quit prompts. Leaving returns 6; otherwise 0x12.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define UH(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FPS W(0x800FC960u)
#define SAVE_BUSY W(0x801A5B3Cu)
#define SAVE_OK W(0x801A5B40u)

extern "C" {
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

static inline int finish(uint32_t s) {
    func_8001083C(s + 0x34, 0x24);
    func_8001083C(s + 0xC0, 0x24);
    func_8001083C(s + 0x14C, 0x24);
    return 6;
}

static inline int leave(uint32_t s) {
    W(W(MGR + 0x518) + 0x5D4) = 0;
    W(s + 0x28) = 0;
    return finish(s);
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

static inline int prompt(uint32_t s, int b_prev, int b_next, int p) {
    if (func_8000650C(W(s + 0x24), b_prev, p))
        nav(s, 0x40, p);
    if (func_8000650C(W(s + 0x24), b_next, p))
        nav(s, 0x48, p);
    return func_8000650C(W(s + 0x24), 1, p);
}

int func_8001BFD8(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    func_8001083C(s + 0x34, 0x24);
    if (func_80015994(W(MGR + 0x518)) != 0)
        return 0x12;
    for (int p = 0; p <= 3; p++) {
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
                    W(s + 0x28) = 0xD;
                } else {
                    W(s + 0x28) = 9;
                }
            } else {
                W(s + 0x28) = func_800078A8(W(s + 0x20), 0, 0) ? 0x12 : 0x13;
                W(s + 0x220) = 0;
                W(s + 0x2B0) = 0;
                W(s + 0x4F0) = 1;
                W(s + 0x3D0) = 1;
                focus_all(s, s + 0x4A8);
            }
            break;
        }
        case 2:
            if (func_80007870(W(s + 0x20), 0, 0) != 0) {
                W(s + 0x28) = 3;
            } else {
                show_choices(s, 0x460);
                UH(s + 0x30) = 0xE9;
                W(s + 0x28) = 7;
            }
            break;
        case 3:
            func_8001083C(s + 0x34, 0xFA);
            if (func_8000788C(W(s + 0x20), 0, 0) != 0) {
                W(s + 0x28) = 7;
                break;
            }
            W(s + 0x220) = 1;
            W(s + 0x2B0) = 1;
            W(s + 0x3D0) = 0;
            W(s + 0x4F0) = 0;
            if (func_80007854(W(s + 0x20), 0, 0) == 0) {
                focus_all(s, s + 0x1D8);
                W(s + 0x28) = 4;
            } else {
                focus_all(s, s + 0x268);
                W(s + 0x28) = 5;
            }
            break;
        case 4:
            func_8001083C(s + 0x34, 0xFA);
            if (func_800077F0(W(s + 0x20), 0, 0) == 0) {
                show_choices(s, 0x340);
                W(s + 0x28) = 0xA;
            } else if (func_800078E0(W(s + 0x20), 0, 0, 3) != 0) {
                SAVE_BUSY = 0;
                W(s + 0x28) = 6;
            } else {
                UH(s + 0x30) = 0x101;
                W(s + 0x28) = 7;
            }
            break;
        case 5:
            func_8001083C(s + 0x34, 0xF0);
            W(s + 0x2AC) = 1;
            W(s + 0x21C) = 1;
            if (prompt(s, 4, 3, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x2AC) = 0;
                W(s + 0x21C) = 0;
                focus_all(s, s + 0x268);
                if (cur == s + 0x268) {
                    W(s + 0x28) = 0;
                    return finish(s);
                }
                if (func_800078E0(W(s + 0x20), 0, 0, 4) != 0) {
                    SAVE_BUSY = 0;
                    W(s + 0x28) = 6;
                } else {
                    W(s + 0x28) = 7;
                }
            }
            break;
        case 6: {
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
                W(s + 0x28) = 8;
                break;
            }
            W(s + 0x220) = ok;
            W(s + 0x2B0) = ok;
            W(s + 0x4F0) = 1;
            W(s + 0x3D0) = 1;
            focus_all(s, s + 0x4A8);
            if (func_800077D4(W(s + 0x20), 0, 0) == 0) {
                W(s + 0x28) = 0x13;
            } else {
                int r = func_800078C4(W(s + 0x20), 0, 0);
                if (r != 0) {
                    W(s + 0x28) = 7;
                    W(W(MGR + 0x518) + 0x5D4) = ok;
                    UH(s + 0x30) = 0xF3;
                } else {
                    W(s + 0x28) = r;
                }
            }
            break;
        }
        case 7:
            func_8001083C(s + 0x34, UH(s + 0x30));
            W(s + 0x4EC) = 1;
            W(s + 0x3CC) = 1;
            if (func_800078C4(W(s + 0x20), 0, 0) == 0 && func_80007870(W(s + 0x20), 0, 0) == 0)
                W(s + 0x45C) = 1;
            if (prompt(s, 6, 5, p)) {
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
                    W(s + 0x28) = 0xF;
                else if (cur == s + 0x4A8)
                    W(s + 0x28) = 0;
                else
                    return leave(s);
            }
            break;
        case 8: {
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
            return 6;
        }
        case 9:
            func_8001083C(s + 0x34, 0xFA);
            if (func_800077F0(W(s + 0x20), 0, 0) != 0) {
                W(s + 0x28) = 2;
            } else {
                show_choices(s, 0x340);
                W(s + 0x28) = 0xA;
            }
            break;
        case 0xA:
            func_8001083C(s + 0x34, 0xF1);
            W(s + 0x33C) = 1;
            W(s + 0x4EC) = 1;
            W(s + 0x3CC) = 1;
            if (prompt(s, 6, 5, p)) {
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
                    W(s + 0x28) = 0xB;
                } else if (cur == s + 0x4A8) {
                    W(s + 0x28) = 0;
                } else {
                    return leave(s);
                }
            }
            break;
        case 0xB:
            func_8001083C(s + 0x34, 0xFF);
            W(s + 0x2AC) = 1;
            W(s + 0x21C) = 1;
            if (prompt(s, 4, 3, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x2AC) = 0;
                W(s + 0x21C) = 0;
                focus_all(s, s + 0x268);
                if (cur == s + 0x268)
                    W(s + 0x28) = 0;
                else
                    W(s + 0x28) = func_800078E0(W(s + 0x20), 0, 0, 1) ? 0xC : 0xD;
            }
            break;
        case 0xC: {
            func_8001083C(s + 0x34, 0xE5);
            uint32_t c = W(s + 0x20);
            if (B(c + 3) != 0xFF)
                break;
            if (func_8000781C(c, 0, 0) != 0) {
                func_800078E0(W(s + 0x20), 0, 0, 0);
                W(s + 0x28) = 0xE;
            } else {
                show_choices(s, 0);
                W(s + 0x28) = func_800077D4(W(s + 0x20), 0, 0) ? 0xD : 0x13;
            }
            break;
        }
        case 0xD:
            func_8001083C(s + 0x34, 0xE6);
            W(s + 0x4EC) = 1;
            W(s + 0x3CC) = 1;
            if (prompt(s, 6, 5, p)) {
                snd(0x13);
                hide_choices(s);
                if (W(s) != s + 0x4A8)
                    return leave(s);
                focus_all(s, s + 0x268);
                W(s + 0x28) = 0;
            }
            break;
        case 0xE: {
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
        case 0xF:
            func_8001083C(s + 0x34, 0x106);
            W(s + 0x2AC) = 1;
            W(s + 0x21C) = 1;
            if (prompt(s, 4, 3, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x2AC) = 0;
                W(s + 0x21C) = 0;
                if (cur == s + 0x268) {
                    focus_all(s, s + 0x268);
                    return leave(s);
                }
                func_8008BCF8(1, 0, 1);
            }
            break;
        case 0x12:
        case 0x13:
            func_8001083C(s + 0x34, W(s + 0x28) == 0x12 ? 0x102 : 0xFC);
            W(s + 0x4EC) = 1;
            W(s + 0x3CC) = 1;
            if (prompt(s, 6, 5, p)) {
                int st = W(s + 0x28);
                if (st == 0x13)
                    snd(0x13);
                hide_choices(s);
                if (W(s) == s + 0x4A8) {
                    if (st == 0x12)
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
    return 0x12;
}
}
