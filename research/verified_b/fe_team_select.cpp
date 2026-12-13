// Front-end two-player team / character select update (0x80024274). Page pg = +0x46D2 (0 or 1); per page the two
// player panels live at +0x20 + pg * 0x11E0 + p * 0x8F0 and each player's state at +0x23E0 + pg * 8 + p * 4:
// 0 = waiting (any face button joins: state 1; start/cancel buttons flag the page toggle; B leaves or goes back a
// page), 1 = choosing (A confirms -> 0 and, if the partner is idle, unlocks the page; left / right scroll the
// character, dragging an idle partner on the same choice along; when both have chosen, B moves both to state 3 and
// rebuilds the panels), 3 = handicap (left / right adjust the page's two handicap bytes in the front end,
// A returns to choosing, B confirms -> 4), 4 = confirmed (A cancels back to 3). While the page is not locked the
// panels are animated toward their targets each frame; the page-toggle buttons flip the panel layout (+0x46D0).
// Afterwards: both pages confirmed -> start (0x10 on a start press), else 0xF when both pads are connected, else 4.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F0000u + (off))

extern "C" {
void func_8001598C(uint32_t fe, int a);
void func_80014408(void *self);
int func_80015994(uint32_t fe);
void func_800104EC(uint32_t panel);
void func_800127E8(uint32_t panel, float x, float y);
void func_8001034C(uint32_t w, float x, float y);
void func_80011284(uint32_t w, float x, float y);
int func_8000650C(uint32_t pads, int button, int pad);
void func_8007AAAC(uint32_t snd, int id);
void func_80011730(uint32_t w, int mode);
void func_80012988(uint32_t panel, int page, int player, int follow);
void func_8001288C(uint32_t panel, int page, int player, int follow);
int func_80012AC8(uint32_t panel);
void func_80010418(uint32_t panel);
void func_80012AD0(uint32_t panel, int on);
void func_8001044C(uint32_t panel, float t, uint32_t a, uint32_t b, uint32_t c, uint32_t d);
int func_800066C8(uint32_t pads, int pad);

static inline void snd(int id) {
    func_8007AAAC(W(MGR + 0x2D894), id);
}

static inline void layout(uint32_t panel, uint32_t a, uint32_t b, uint32_t c, uint32_t d) {
    func_8001044C(panel, K(0x24B4), a, b, c, d);
}

int func_80024274(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    uint32_t pads = W(MGR + 0x4FC);
    func_8001598C(W(MGR + 0x518), 1);
    func_80014408(self);
    if (func_80015994(W(MGR + 0x518)) == 0) {
        uint32_t pg = B(s + 0x46D2);
        uint32_t ready = s + 0x46C8 + pg * 4, st = s + 0x23E0 + pg * 8;
        int done = 0;
        for (uint8_t p = 0; p != 2; p++) {
            if (W(ready) == 0) {
                uint32_t o = pg * 0x11E0 + p * 0x8F0, panel = s + 0x20 + o;
                func_800104EC(panel);
                F(s + 0x5C + o) = F(s + 0x4C + o);
                F(s + 0x60 + o) = F(s + 0x50 + o);
                func_800127E8(panel, F(s + 0x54 + o), F(s + 0x58 + o));
                uint32_t a = p * 0x5C4 + pg * 0xB88, b = p * 0xA0 + pg * 0x140;
                F(s + 0x29A4 + a) = F(s + 0x5C + o);
                F(s + 0x40B4 + b) = F(s + 0x5C + o);
                F(s + 0x29A8 + a) = F(s + 0x60 + o);
                F(s + 0x40B8 + b) = F(s + 0x60 + o);
                float x = F(s + 0x54 + o);
                if (x < K(0x24B0))
                    x = -x;
                float y = F(s + 0x58 + o);
                func_8001034C(s + 0x40EC + pg * 0x140 + p * 0xA0, x, y);
                func_80011284(s + 0x2968 + pg * 0xB88 + p * 0x5C4, x, y);
            }
            if (done)
                continue;
            uint32_t me = st + p * 4, other = st + (p == 0) * 4;
            int toggle = 0;
            switch (W(me)) {
            case 0:
                if (func_8000650C(pads, 1, p) || func_8000650C(pads, 0, p) || func_8000650C(pads, 3, p) ||
                    func_8000650C(pads, 4, p)) {
                    W(s + 0x40BC + p * 0xA0 + pg * 0x140) = 0;
                    W(s + 0x29AC + p * 0x5C4 + pg * 0xB88) = 0;
                    W(s + 0x64 + p * 0x8F0 + pg * 0x11E0) = 1;
                    W(me) = 1;
                    snd(4);
                }
                if (func_8000650C(pads, 5, p) || func_8000650C(pads, 6, p)) {
                    toggle = 1;
                    snd(5);
                }
                if (func_8000650C(pads, 2, p)) {
                    snd(1);
                    if (W(other) == 0) {
                        if (B(s + 0x46D2) != 1)
                            return 4;
                        W(s + 0x4568) = 1;
                        W(s + 0x45F4) = 0;
                        B(s + 0x46D2) = 0;
                        func_80011730(s + 0x23F0, 0);
                        W(s + 0x23E4) = 3;
                        W(s + 0x23E0) = 3;
                    }
                }
                break;
            case 1: {
                if (func_8000650C(pads, 2, p)) {
                    snd(1);
                    W(s + 0x40BC + p * 0xA0 + pg * 0x140) = 1;
                    W(s + 0x29AC + p * 0x5C4 + pg * 0xB88) = 1;
                    W(s + 0x64 + p * 0x8F0 + pg * 0x11E0) = 0;
                    W(me) = 0;
                    W(ready) = 0;
                    if (W(other) == 0)
                        W(s + 0x4568 + pg * 0x8C) = 1;
                }
                uint32_t base = s + pg * 0x11E0 + 0x20, mine = base + p * 0x8F0, theirs = base + (p == 0) * 0x8F0;
                if (func_8000650C(pads, 3, p)) {
                    func_80012988(mine, pg, p, W(other) == 0);
                    if (W(other) == 0) {
                        int c = func_80012AC8(mine);
                        if (c == func_80012AC8(theirs))
                            func_80012988(theirs, pg, p == 0, 1);
                    }
                }
                if (func_8000650C(pads, 4, p)) {
                    func_8001288C(mine, pg, p, W(other) == 0);
                    if (W(other) == 0) {
                        int c = func_80012AC8(mine);
                        if (c == func_80012AC8(theirs))
                            func_8001288C(theirs, pg, p == 0, 1);
                    }
                }
                if (func_8000650C(pads, 5, p) || func_8000650C(pads, 6, p)) {
                    toggle = 1;
                    snd(5);
                }
                if (func_8000650C(pads, 1, p)) {
                    if (W(other) == 1) {
                        W(ready) = 1;
                        W(s + 0x2434 + pg * 0x2BC) = 1;
                        done = 1;
                        W(st + 4) = 3;
                        W(st) = 3;
                        for (uint8_t k = 0; k != 2; k++) {
                            uint32_t o = k * 0x8F0 + pg * 0x11E0;
                            func_80010418(base + k * 0x8F0);
                            F(s + 0x5C + o) = F(s + 0x4C + o);
                            F(s + 0x60 + o) = F(s + 0x50 + o);
                            func_800127E8(base + k * 0x8F0, F(s + 0x54 + o), F(s + 0x58 + o));
                        }
                        func_80012AD0(base, 1);
                        func_80012AD0(base + 0x8F0, 1);
                        snd(2);
                    } else {
                        snd(0x13);
                    }
                }
                break;
            }
            case 3:
                if (func_8000650C(pads, 3, p)) {
                    uint32_t h = W(MGR + 0x518) + 0x564 + pg * 0x17;
                    uint8_t v = B(h);
                    if (v != 0) {
                        B(h) = v - 1;
                        uint32_t h2 = W(MGR + 0x518) + 0x565 + pg * 0x17;
                        B(h2) = B(h2) - 1;
                        snd(0);
                    }
                }
                if (func_8000650C(pads, 4, p)) {
                    uint32_t h = W(MGR + 0x518) + 0x564 + pg * 0x17;
                    uint8_t v = B(h);
                    if (v <= 4) {
                        B(h) = v + 1;
                        uint32_t h2 = W(MGR + 0x518) + 0x565 + pg * 0x17;
                        B(h2) = B(h2) + 1;
                    }
                    snd(0);
                }
                if (func_8000650C(pads, 2, p)) {
                    snd(1);
                    W(s + 0x2434 + pg * 0x2BC) = 0;
                    W(ready) = 0;
                    W(st + 4) = 1;
                    W(st) = 1;
                }
                if (func_8000650C(pads, 1, p)) {
                    snd(0x13);
                    if (pg == 0) {
                        func_80011730(s + 0x23F0, 4);
                        B(s + 0x46D2) = 1;
                        W(s + 0x4568) = pg;
                        W(s + 0x45F4) = 1;
                    } else {
                        func_80011730(s + pg * 0x2BC + 0x23F0, 3);
                    }
                    W(st + 4) = 4;
                    W(st) = 4;
                }
                break;
            case 4:
                if (func_8000650C(pads, 2, p)) {
                    snd(1);
                    if (pg == 1)
                        W(s + 0x45F4) = pg;
                    W(s + 0x2434 + pg * 0x2BC) = 1;
                    func_80011730(s + pg * 0x2BC + 0x23F0, 0);
                    W(st + 4) = 3;
                    W(st) = 3;
                }
                break;
            }
            if (toggle && W(ready) == 0) {
                uint32_t flip = s + 0x46D0 + pg;
                if (B(flip) == 0) {
                    B(flip) = 1;
                    if (pg == 0) {
                        layout(s + 0x20, 0x80173DB8u, 0x80173DC0u, 0x80173DC8u, 0x80173DD0u);
                        layout(s + 0x910, 0x80173DC8u, 0x80173DD0u, 0x80173DB8u, 0x80173DC0u);
                    } else {
                        layout(s + 0x1200, 0x80173DD8u, 0x80173DE0u, 0x80173DE8u, 0x80173DF0u);
                        layout(s + 0x1AF0, 0x80173DE8u, 0x80173DF0u, 0x80173DD8u, 0x80173DE0u);
                    }
                } else {
                    B(flip) = 0;
                    if (pg == 0) {
                        layout(s + 0x910, 0x80173DB8u, 0x80173DC0u, 0x80173DC8u, 0x80173DD0u);
                        layout(s + 0x20, 0x80173DC8u, 0x80173DD0u, 0x80173DB8u, 0x80173DC0u);
                    } else {
                        layout(s + 0x1AF0, 0x80173DD8u, 0x80173DE0u, 0x80173DE8u, 0x80173DF0u);
                        layout(s + 0x1200, 0x80173DE8u, 0x80173DF0u, 0x80173DD8u, 0x80173DE0u);
                    }
                }
            }
        }
    }
    if (W(s + 0x23E0) == 4 && W(s + 0x23E8) == 4) {
        W(s + 0x45F4) = 0;
        W(s + 0x4680) = 1;
        W(s + 0x4568) = 0;
        if (func_8000650C(pads, 0, 0) || func_8000650C(pads, 0, 1))
            return 0x10;
    } else {
        W(s + 0x4680) = 0;
    }
    uint8_t n = func_800066C8(pads, 0) != 0;
    if (func_800066C8(pads, 1) != 0)
        n = n + 1;
    return n == 2 ? 0xF : 4;
}
}
