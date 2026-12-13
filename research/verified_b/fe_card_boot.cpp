// Front-end boot-time memory-card load screen update (0x8001A0D4). Layout: status line +0x24, state +0x20, card slot
// +0x5B8 (ready when byte +3 is 0xFF, result word +0x30), pads +0x5BC, frame counter +0x5C0, message ids +0x5C4 /
// +0x5C6; prompts +0x1C8 / +0x258, buttons at +0x2E8 / +0x378 / +0x498 / +0x528, visibility words +0x20C.. +0x570.
// States: 0 / 1 probe and mount, 2 / 3 / 0x13 / 0x15 continue-without-saving prompts, 4 / 0xE / 0x19 timed exits,
// 5 / 6 / 7 / 8 check and load the save (8 applies it via 0x80029C74), 9 / 0xD error prompts, 0xA loaded (restores
// the sound volumes and language from the settings block 0x801A5B48), 0xB / 0xF / 0x10 / 0x11 / 0x16 choices,
// 0xC / 0x12 / 0x14 / 0x17 / 0x18 create / format flow (flags 0x801A5B38 / 0x801A5B34). Leaving returns 2, else 1.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define UH(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FPS W(0x800FC960u)
#define SAVE_BUSY W(0x801A5B38u)
#define SAVE_OK W(0x801A5B34u)
#define SETTINGS 0x801A5B48u

extern "C" {
void func_8001083C(uint32_t w, int id);
void func_8001598C(uint32_t fe, int a);
int func_80015994(uint32_t fe);
int func_8000650C(uint32_t pads, int button, int pad);
void func_8007AAAC(uint32_t snd, int id);
void func_8007AD0C(uint32_t snd, float a, float b);
void func_80010040(int language);
int func_80029C74(void);
void func_8008BCF8(int a, int b, int c);
int func_800077D4(uint32_t card, int a, int b);
int func_800077F0(uint32_t card, int a, int b);
int func_8000781C(uint32_t card, int a, int b);
int func_80007838(uint32_t card, int a, int b);
int func_80007854(uint32_t card, int a, int b);
int func_80007870(uint32_t card, int a, int b);
int func_8000788C(uint32_t card, int a, int b);
int func_800078A8(uint32_t card, int a, int b);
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

static inline int prompt(uint32_t s, int b_prev, int b_next, int p) {
    if (func_8000650C(W(s + 0x5BC), b_prev, p))
        nav(s, 0x40, p);
    if (func_8000650C(W(s + 0x5BC), b_next, p))
        nav(s, 0x48, p);
    return func_8000650C(W(s + 0x5BC), 1, p);
}

static inline void show_choices(uint32_t s) {
    W(s + 0x2A0) = 0;
    W(s + 0x210) = 0;
    W(s + 0x4E0) = 1;
    W(s + 0x450) = 1;
}

static inline void hide_choices(uint32_t s) {
    W(s + 0x2A0) = 1;
    W(s + 0x210) = 1;
    W(s + 0x4E0) = 0;
    W(s + 0x450) = 0;
    W(s + 0x4DC) = 0;
    W(s + 0x44C) = 0;
}

static inline int ready(uint32_t s) {
    return B(W(s + 0x5B8) + 3) == 0xFF;
}

static inline int tick(uint32_t s, uint32_t limit) {
    uint32_t t = W(s + 0x5C0) + 1;
    W(s + 0x5C0) = t;
    return t >= limit;
}

static inline void after_choice(uint32_t s, uint32_t cur) {
    if (cur == s + 0x498) {
        snd(0x13);
        W(s + 0x20) = 0;
    } else {
        focus_all(s, s + 0x258);
        snd(0x13);
        W(s + 0x20) = 4;
    }
}

int func_8001A0D4(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    func_8001083C(s + 0x24, 0x24);
    func_8001598C(W(MGR + 0x518), 1);
    if (func_80015994(W(MGR + 0x518)) != 0)
        return 1;
    for (int p = 0; p <= 3; p++) {
        int st = W(s + 0x20);
        switch (st) {
        case 0: {
            func_8001083C(s + 0x24, 0xFA);
            uint32_t c = W(s + 0x5B8);
            if (B(c + 3) != 0xFF)
                break;
            uint32_t t = W(s + 0x5C0) + 1;
            W(s + 0x5C0) = t;
            if (t > FPS + FPS) {
                func_800078E0(c, 0, 0, 0);
                W(s + 0x5C0) = 0;
                W(s + 0x20) = 1;
            }
            break;
        }
        case 1:
            func_8001083C(s + 0x24, 0xFA);
            if (!ready(s))
                break;
            if (func_800077D4(W(s + 0x5B8), 0, 0) != 0) {
                if (func_80007838(W(s + 0x5B8), 0, 0) != 0) {
                    W(s + 0x450) = 1;
                    W(s + 0x210) = 0;
                    W(s + 0x2A0) = 0;
                    W(s + 0x4E0) = 1;
                    focus_all(s, s + 0x498);
                    W(s + 0x20) = 0x13;
                } else {
                    W(s + 0x20) = 5;
                }
            } else {
                W(s + 0x20) = func_800078A8(W(s + 0x5B8), 0, 0) ? 2 : 3;
                W(s + 0x210) = 0;
                W(s + 0x2A0) = 0;
                W(s + 0x4E0) = 1;
                W(s + 0x450) = 1;
                focus_all(s, s + 0x498);
            }
            break;
        case 2:
        case 3:
        case 0x13:
        case 0x15:
        case 0x18:
            func_8001083C(s + 0x24, st == 2 ? 0x102 : st == 3 ? 0xFC : st == 0x15 ? 0xFB : 0xE6);
            W(s + 0x4DC) = 1;
            W(s + 0x44C) = 1;
            if (prompt(s, 6, 5, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                hide_choices(s);
                if (st == 0x18) {
                    snd(0x13);
                    W(s + 0x20) = cur == s + 0x498 ? 0 : 4;
                } else {
                    after_choice(s, cur);
                }
            }
            break;
        case 4:
        case 0xE:
            if (st == 0xE)
                func_8001083C(s + 0x24, 0xED);
            if (tick(s, FPS + FPS)) {
                W(s + 0x5C0) = 0;
                W(s + 0x20) = 0;
                W(W(MGR + 0x518) + 0x5D4) = st == 0xE;
                return 2;
            }
            break;
        case 5:
            func_8001083C(s + 0x24, 0xFA);
            if (func_800077F0(W(s + 0x5B8), 0, 0) == 0) {
                show_choices(s);
                W(s + 0x3C0) = 1;
                focus_all(s, s + 0x498);
                W(s + 0x20) = 0x10;
            } else {
                W(s + 0x20) = 6;
            }
            break;
        case 6:
            if (func_80007870(W(s + 0x5B8), 0, 0) == 0) {
                show_choices(s);
                W(s + 0x570) = 1;
                focus_all(s, s + 0x498);
                UH(s + 0x5C4) = 0xE9;
                W(s + 0x20) = 0xD;
            } else {
                W(s + 0x20) = 7;
            }
            break;
        case 7:
            func_8001083C(s + 0x24, 0xFA);
            if (func_8000788C(W(s + 0x5B8), 0, 0) != 0) {
                W(s + 0x20) = 0x15;
            } else if (func_80007854(W(s + 0x5B8), 0, 0) == 0) {
                W(s + 0x450) = 0;
                W(s + 0x210) = 1;
                W(s + 0x2A0) = 1;
                W(s + 0x4E0) = 0;
                focus_all(s, s + 0x1C8);
                W(s + 0x20) = 0xB;
            } else if (func_800078E0(W(s + 0x5B8), 0, 0, 5) != 0) {
                W(s + 0x20) = 8;
            } else {
                show_choices(s);
                focus_all(s, s + 0x498);
                W(s + 0x20) = 9;
                UH(s + 0x5C6) = 0xEB;
            }
            break;
        case 8: {
            func_8001083C(s + 0x24, 0xE7);
            uint32_t c = W(s + 0x5B8);
            if (B(c + 3) != 0xFF)
                break;
            if (!tick(s, FPS * 4))
                break;
            W(s + 0x5C0) = 0;
            if ((int)W(c + 0x30) < 0) {
                show_choices(s);
                focus_all(s, s + 0x498);
                W(s + 0x20) = 9;
                UH(s + 0x5C6) = 0xEB;
                if (func_8000788C(W(s + 0x5B8), 0, 0) != 0) {
                    W(s + 0x330) = 1;
                    UH(s + 0x5C6) = 0xFB;
                } else if (func_800077D4(W(s + 0x5B8), 0, 0) == 0) {
                    UH(s + 0x5C6) = 0xEC;
                }
            } else if (func_80029C74() == 0) {
                W(s + 0x20) = 9;
                UH(s + 0x5C6) = 0xFB;
            } else {
                W(s + 0x20) = 0xA;
            }
            break;
        }
        case 9:
            func_8001083C(s + 0x24, UH(s + 0x5C6));
            W(s + 0x4DC) = 1;
            W(s + 0x44C) = 1;
            if (func_8000788C(W(s + 0x5B8), 0, 0) != 0)
                W(s + 0x32C) = 1;
            if (prompt(s, 6, 5, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x2A0) = 1;
                W(s + 0x330) = 0;
                W(s + 0x32C) = 0;
                W(s + 0x210) = 1;
                W(s + 0x4E0) = 0;
                W(s + 0x450) = 0;
                W(s + 0x4DC) = 0;
                W(s + 0x44C) = 0;
                if (cur == s + 0x2E8) {
                    focus_all(s, s + 0x258);
                    snd(0x13);
                    W(s + 0x20) = 0x16;
                } else {
                    after_choice(s, cur);
                }
            }
            break;
        case 0xA:
            func_8001083C(s + 0x24, 0xEA);
            if (tick(s, FPS + FPS)) {
                W(s + 0x5C0) = 0;
                W(s + 0x20) = 0;
                W(W(MGR + 0x518) + 0x5D4) = 1;
                func_8007AD0C(W(MGR + 0x2D894), F(SETTINGS + 0xC4), F(SETTINGS + 0xC0));
                func_80010040(B(SETTINGS + 0xBC));
                return 2;
            }
            break;
        case 0xB:
            func_8001083C(s + 0x24, 0x100);
            W(s + 0x29C) = 1;
            W(s + 0x20C) = 1;
            if (prompt(s, 4, 3, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x20C) = 0;
                W(s + 0x29C) = 0;
                if (cur == s + 0x258) {
                    W(s + 0x20) = 0;
                    W(W(MGR + 0x518) + 0x5D4) = 0;
                    focus_all(s, s + 0x258);
                    return 2;
                }
                focus_all(s, s + 0x258);
                if (func_800077F0(W(s + 0x5B8), 0, 0) == 0) {
                    show_choices(s);
                    W(s + 0x3C0) = 1;
                    focus_all(s, s + 0x498);
                    W(s + 0x20) = 0x10;
                } else if (func_80007870(W(s + 0x5B8), 0, 0) == 0) {
                    show_choices(s);
                    W(s + 0x570) = 1;
                    focus_all(s, s + 0x498);
                    UH(s + 0x5C4) = 0xE9;
                    W(s + 0x20) = 0xD;
                } else if (func_800078E0(W(s + 0x5B8), 0, 0, 3) != 0) {
                    SAVE_BUSY = 0;
                    W(s + 0x20) = 0xC;
                }
            }
            break;
        case 0xC: {
            func_8001083C(s + 0x24, 0xEE);
            uint32_t c = W(s + 0x5B8);
            if (B(c + 3) != 0xFF)
                break;
            if (SAVE_BUSY == 0) {
                SAVE_BUSY = 1;
                SAVE_OK = (int)W(c + 0x30) >= 0;
            }
            if (!tick(s, FPS))
                break;
            W(s + 0x5C0) = 0;
            W(s + 0x20) = SAVE_OK == 0 ? 0 : 0xE;
            break;
        }
        case 0xD:
            func_8001083C(s + 0x24, UH(s + 0x5C4));
            W(s + 0x4DC) = 1;
            W(s + 0x44C) = 1;
            if (func_80007870(W(s + 0x5B8), 0, 0) == 0)
                W(s + 0x56C) = 1;
            if (prompt(s, 6, 5, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x2A0) = 1;
                W(s + 0x56C) = 0;
                W(s + 0x570) = 0;
                W(s + 0x210) = 1;
                W(s + 0x4E0) = 0;
                W(s + 0x450) = 0;
                W(s + 0x4DC) = 0;
                W(s + 0x44C) = 0;
                if (cur == s + 0x528) {
                    W(s + 0x20) = 0xF;
                    focus_all(s, s + 0x258);
                } else if (cur == s + 0x498) {
                    W(s + 0x20) = 0;
                } else {
                    focus_all(s, s + 0x258);
                    W(s + 0x20) = 4;
                }
            }
            break;
        case 0xF:
            func_8001083C(s + 0x24, 0x106);
            W(s + 0x29C) = 1;
            W(s + 0x20C) = 1;
            if (prompt(s, 4, 3, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x29C) = 0;
                W(s + 0x20C) = 0;
                if (cur == s + 0x258) {
                    focus_all(s, s + 0x258);
                    W(s + 0x20) = 0;
                } else {
                    func_8008BCF8(1, 0, 1);
                }
            }
            break;
        case 0x10:
            func_8001083C(s + 0x24, 0xF1);
            W(s + 0x3BC) = 1;
            W(s + 0x4DC) = 1;
            W(s + 0x44C) = 1;
            if (prompt(s, 6, 5, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x2A0) = 1;
                W(s + 0x3C0) = 0;
                W(s + 0x3BC) = 0;
                W(s + 0x210) = 1;
                W(s + 0x4E0) = 0;
                W(s + 0x450) = 0;
                W(s + 0x4DC) = 0;
                W(s + 0x44C) = 0;
                if (cur == s + 0x378) {
                    focus_all(s, s + 0x258);
                    W(s + 0x20) = 0x11;
                } else if (cur == s + 0x498) {
                    W(s + 0x20) = 0;
                } else {
                    focus_all(s, s + 0x258);
                    W(s + 0x20) = 4;
                }
            }
            break;
        case 0x11:
        case 0x16:
            func_8001083C(s + 0x24, st == 0x11 ? 0xFF : 0x103);
            W(s + 0x29C) = 1;
            W(s + 0x20C) = 1;
            if (prompt(s, 4, 3, p)) {
                snd(0x13);
                uint32_t cur = W(s);
                W(s + 0x29C) = 0;
                W(s + 0x20C) = 0;
                focus_all(s, s + 0x258);
                if (cur == s + 0x258) {
                    if (st == 0x11)
                        W(W(MGR + 0x518) + 0x5D4) = 0;
                    W(s + 0x20) = 0;
                } else if (st == 0x11) {
                    W(s + 0x20) = func_800078E0(W(s + 0x5B8), 0, 0, 1) ? 0x12 : 0x13;
                } else {
                    W(s + 0x20) = func_800078E0(W(s + 0x5B8), 0, 0, 6) ? 0x17 : 0x13;
                }
            }
            break;
        case 0x12:
            func_8001083C(s + 0x24, 0xE5);
            if (!ready(s))
                break;
            if (func_8000781C(W(s + 0x5B8), 0, 0) != 0) {
                func_800078E0(W(s + 0x5B8), 0, 0, 0);
                W(s + 0x20) = 0x14;
            } else {
                show_choices(s);
                focus_all(s, s + 0x498);
                W(s + 0x20) = func_800077D4(W(s + 0x5B8), 0, 0) ? 0x13 : 3;
            }
            break;
        case 0x14: {
            func_8001083C(s + 0x24, 0xE8);
            uint32_t c = W(s + 0x5B8);
            if (B(c + 3) != 0xFF)
                break;
            if (!tick(s, FPS + FPS))
                break;
            W(s + 0x5C0) = 0;
            if (func_800078E0(c, 0, 0, 0) != 0) {
                SAVE_BUSY = 0;
                W(s + 0x20) = 0;
            } else {
                W(s + 0x20) = 0xD;
                UH(s + 0x5C4) = 0x101;
            }
            break;
        }
        case 0x17: {
            func_8001083C(s + 0x24, 0x104);
            uint32_t c = W(s + 0x5B8);
            if (B(c + 3) != 0xFF)
                break;
            if ((int)W(c + 0x30) < 0) {
                W(s + 0x210) = 0;
                W(s + 0x2A0) = 0;
                W(s + 0x4E0) = 1;
                W(s + 0x450) = 1;
                W(s + 0x20) = func_800077D4(c, 0, 0) ? 0x18 : 3;
            } else {
                W(s + 0x20) = 0x19;
            }
            break;
        }
        case 0x19:
            func_8001083C(s + 0x24, 0x105);
            if (!ready(s))
                break;
            if (tick(s, FPS + FPS)) {
                W(s + 0x5C0) = 0;
                W(s + 0x20) = 0;
            }
            break;
        }
    }
    return 1;
}
}
