// Front end: results screen initialisation (0x80027480) and input (0x80027CE4). Teams are ranked by their score
// (B(MGR+0x2C0 + team), a restart-on-swap sort); when the best score reaches the target B(MGR+0x2CA) the match is
// over (+0x24) and every row except the winner's is greyed out. Each row shows the team label (the character class
// of its first player in team games, otherwise the player slot), a portrait bitmap chosen by that class and the score.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FE W(MGR + 0x518)
#define K(off) F(0x800F2000u + (off))
#define L(off) F(0x80173E00u + (off))
#define SCORE(t) B(MGR + 0x2C0 + (t))
#define TEAMS B(MGR + 0x2D875)
#define WHITE ((const char *)0x80173E48u)
#define GREY ((const char *)0x80173E68u)

extern "C" {
void func_8001083C(uint8_t *label, int text);
void func_80010844(uint8_t *label, int text);
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_80010660(uint8_t *label, const char *s);
void func_80011420(uint8_t *control, int a, int b);
void func_80010700(uint8_t *bitmap, uint32_t gds, const char *shader);
void func_8001034C(uint8_t *sprite, float sx, float sy);
void func_80014460(uint8_t *self);
int func_80027E1C(uint8_t *self);
void func_8001598C(uint32_t fe, int v);
void func_80014408(uint8_t *self);
int func_80028070(uint8_t *self);
void func_8000668C(uint32_t pads, int v);
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_8007AAAC(uint32_t bank, int sound);
void func_80027ED0(uint8_t *self);
}

typedef void (*AddFn)(uint32_t self, uint8_t *control);

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline void add(uint8_t *self, uint8_t *control) {
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), control);
}

extern "C" void func_80027480(uint8_t *self) {
    struct {                    // mirrors sp+8 .. sp+0x3C
        uint32_t order[4];
        uint32_t slot[4];
        uint32_t cls[4];
        uint32_t teams;
    } f;
    W(self + 0x20) = 0;
    uint8_t *title = self + 0x28;
    func_8001083C(title, 0xD7);
    F(self + 0x64) = K(0x5C4);
    F(self + 0x68) = K(0x5C8);
    func_80010E74(title, K(0x5CC));
    func_8001084C(title, 1);
    func_80010660(title, WHITE);
    W(self + 0x7C) = 0;
    W(self + 0x6C) = 1;
    add(self, title);
    f.teams = B(MGR + 0x2D875) < B(MGR + 0x2D874);
    for (int k = 3; k >= 0; k--)
        f.order[k] = k;
    for (int k = 1; k < TEAMS;) {
        uint32_t a = f.order[k - 1], b = f.order[k];
        if (SCORE(b) > SCORE(a)) {
            f.order[k] = a;
            f.order[k - 1] = b;
            k = 1;
        } else {
            k++;
        }
    }
    W(self + 0x24) = SCORE(f.order[0]) >= B(MGR + 0x2CA);
    if (W(self + 0x24) != 0)
        func_80011420(self + 0x8AC, 0x24, 0x91);
    else
        func_80011420(self + 0x8AC, 0x90, 0x91);
    add(self, self + 0x8AC);
    add(self, self + 0xB4);
    func_8001083C(self + 0x140, W(self + 0x24) != 0 ? 0xE3 : 0xD6);
    F(self + 0x17C) = K(0x5D0);
    F(self + 0x180) = K(0x5D4);
    func_80010E74(self + 0x140, K(0x5D8));
    func_8001084C(self + 0x140, 1);
    func_80010660(self + 0x140, WHITE);
    W(self + 0x184) = 1;
    W(self + 0x194) = 0;
    add(self, self + 0x140);
    for (int i = 0; i < TEAMS; i++) {
        uint32_t player = W(MGR + 0x2D528 + f.order[i] * 0x38);
        f.cls[i] = B(player + 0xB386);
        f.slot[i] = B(player + 0xB385);
    }
    for (int i = 0; i < TEAMS; i++) {
        uint8_t *name = self + 0x1CC + i * 0x8C;
        if (f.teams != 0) {
            func_8001083C(name, (uint16_t)(*(volatile uint16_t *)((uint8_t *)&f.cls[i] + 2) + 0xCA));
        } else {
            switch (f.slot[i]) {
            case 0: func_8001083C(name, 0x12); break;
            case 1: func_8001083C(name, 0x13); break;
            case 2: func_8001083C(name, 0xB1); break;
            case 3: func_8001083C(name, 0xB2); break;
            }
        }
        float y = fmadds((float)i, K(0x5E8), K(0x5EC));
        F(self + 0x208 + i * 0x8C) = K(0x5DC);
        F(self + 0x20C + i * 0x8C) = y;
        func_8001084C(name, 0);
        func_80010E74(name, K(0x5CC));
        uint8_t *bm = self + 0x62C + i * 0xA0;
        F(bm + 0x3C) = F(self + 0x208 + i * 0x8C) + L(0x80);
        F(bm + 0x40) = F(self + 0x20C + i * 0x8C) + L(0x84);
        W(bm + 0x44) = 1;
        switch (f.cls[i]) {
        case 0: func_80010700(bm, FE + 0x468, (const char *)0x800F25A4u); break;
        case 1: func_80010700(bm, FE + 0x468, (const char *)0x800F25ACu); break;
        case 2: func_80010700(bm, FE + 0x468, (const char *)0x800F25B4u); break;
        case 3: func_80010700(bm, FE + 0x468, (const char *)0x800F25BCu); break;
        }
        func_8001034C(bm + 0x74, L(0x88), L(0x8C));
        if (W(self + 0x24) != 0 && i > 0)
            func_80010660(bm, GREY);
        add(self, bm);
        func_80010660(name, W(self + 0x24) != 0 && i > 0 ? GREY : WHITE);
        W(self + 0x220 + i * 0x8C) = 0;
        W(self + 0x210 + i * 0x8C) = 1;
        uint8_t *score = self + 0x3FC + i * 0x8C;
        func_8001083C(score, SCORE(f.order[i]) + 0x5F);
        F(self + 0x438 + i * 0x8C) = K(0x5C4);
        F(self + 0x43C + i * 0x8C) = fmadds((float)i, K(0x5E8), K(0x5EC));
        func_80010E74(score, K(0x5CC));
        func_8001084C(score, 1);
        func_80010660(score, W(self + 0x24) != 0 && i > 0 ? GREY : WHITE);
        W(self + 0x450 + i * 0x8C) = 0;
        W(self + 0x440 + i * 0x8C) = 1;
        add(self, name);
        add(self, score);
    }
    uint8_t *target = self + 0xB4;
    uint8_t goal = B(MGR + 0x2CA);
    func_8001083C(target, 0xD8);
    func_80010844(target, (uint8_t)(goal + 0x5F));
    F(self + 0xF0) = L(0x7C);
    F(self + 0xF4) = K(0x5F0);
    func_80010E74(target, L(0x78));
    func_8001084C(target, 0);
    W(self + 0x108) = 0;
    W(self + 0xF8) = 1;
    func_80010660(target, WHITE);
    func_80014460(self);
}

extern "C" int func_80027CE4(uint8_t *self) {
    if (W(self + 0x20) != 0)
        return func_80027E1C(self);
    func_8001598C(FE, 1);
    func_80014408(self);
    if (func_80028070(self) == 4) {
        func_8000668C(W(MGR + 0x4FC), 0);
        return 4;
    }
    for (int p = 0; p <= 3; p++) {
        if (func_8000650C(W(MGR + 0x4FC), 1, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            if (W(self + 0x24) != 0) {
                func_80027ED0(self);
                return 4;
            }
            return 0x10;
        }
        if (W(self + 0x24) == 0 && func_8000650C(W(MGR + 0x4FC), 2, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            W(self + 0x20) = 1;
            return 0xD;
        }
    }
    return 0xD;
}
