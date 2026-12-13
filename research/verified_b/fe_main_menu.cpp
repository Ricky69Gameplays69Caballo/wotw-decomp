// Front end: team screen name-box edit (0x8002195C), main menu initialisation (0x80021A6C) and main menu input
// (0x80021E58). The main menu lists its items (+0xAC, +0x37C, +0x40C, +0x1CC, +0x13C, +0x2EC, +0x25C, +0x49C) down
// the screen; confirming the focused item (W(self + 0)) returns the screen to open.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F2000u + (off))

extern "C" {
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_8007AAAC(uint32_t bank, int sound);
void func_800122CC(uint8_t *box);
void func_80012240(uint8_t *box);
void func_80012358(uint8_t *box);
void func_8001083C(uint8_t *label, int text);
void func_80010844(uint8_t *label, int text);
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_80011420(uint8_t *control, int a, int b);
void func_8001598C(uint32_t fe, int v);
int func_80015994(uint32_t fe);
}

typedef void (*AddFn)(uint32_t self, uint8_t *control);
typedef void (*ChoiceFn)(uint32_t self, uint8_t *control, int k);
typedef void (*PadFn)(uint32_t self, int pad);

extern "C" void func_8002195C(uint8_t *self, int p) {
    uint32_t pads = W(MGR + 0x4FC);
    if (func_8000650C(pads, 7, p) == 0 && func_8000650C(pads, 8, p) == 0)
        return;
    uint32_t col = (uint32_t)(self + 0x641C + p * 4);
    uint32_t character = B(W(MGR + 0x518) + 0x56B + W(col) * 0x17);
    if (B(0x801A5B4Du + character * 6) <= 1) {
        func_8007AAAC(W(MGR + 0x2D894), 1);
        return;
    }
    if (func_8000650C(pads, 7, p) != 0)
        func_800122CC(self + 0x426C + W(col) * 0x740);
    else
        func_80012240(self + 0x426C + W(col) * 0x740);
    func_80012358(self + 0x426C + W(col) * 0x740);
}

static void item(uint8_t *it, int text, float x, float y) {
    func_8001083C(it, text);
    func_80010844(it, 0x24);
    func_80010E74(it, K(0x3E4));
    F(it + 0x40) = y;
    F(it + 0x3C) = x;
    func_8001084C(it, 1);
}

static inline void add(uint8_t *self, uint8_t *control) {
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), control);
}

extern "C" void func_80021A6C(uint8_t *self) {
    float x = K(0x3D8);
    F(self + 0x5C) = x;
    F(self + 0x60) = K(0x3DC);
    float y = K(0x3D4);
    uint8_t *title = self + 0x20;
    func_8001083C(title, 0x1E);
    func_80010844(title, 0x24);
    func_80010E74(title, K(0x3E0));
    func_8001084C(title, 1);
    W(self + 0x74) = 0;
    W(self + 0x64) = 1;
    item(self + 0xAC, 0x5C, x, y);
    B(self + 0x138) = 0;
    float step = K(0x3E8);
    y = y + step;
    item(self + 0x37C, 0x1F, x, y);
    y = y + step;
    item(self + 0x40C, 0x21, x, y);
    item(self + 0x1CC, 0x5B, x, y);
    item(self + 0x13C, 0x5A, x, y);
    y = y + step;
    item(self + 0x2EC, 0x6A, x, y);
    y = y + step;
    item(self + 0x25C, 0x6C, x, y);
    y = y + step;
    y = y + step;
    item(self + 0x49C, 0x7B, x, y);
    func_80011420(self + 0x52C, 0x4A, 0x4B);
    W(self + 0x570) = 1;
    W(self + 0x574) = 0;
    static const uint16_t order[8] = {0x20, 0x52C, 0xAC, 0x37C, 0x13C, 0x2EC, 0x25C, 0x49C};
    for (int k = 0; k < 8; k++)
        add(self, self + order[k]);
    for (int k = 0; k < 2; k++) {
        uint32_t vt = W(self + 0x1C);
        ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), self + 0xAC, k);
    }
}

extern "C" int func_80021E58(uint8_t *self) {
    uint32_t pads = W(MGR + 0x4FC);
    func_8001598C(W(MGR + 0x518), 1);
    if (func_80015994(W(MGR + 0x518)) != 0)
        return 6;
    for (uint8_t p = 0; p != 4; p++) {
        if (func_8000650C(pads, 6, p) != 0) {
            uint32_t vt = W(self + 0x1C);
            ((PadFn)W(vt + 0x44))((uint32_t)self + SH(vt + 0x40), p);
        }
        if (func_8000650C(pads, 5, p) != 0) {
            uint32_t vt = W(self + 0x1C);
            ((PadFn)W(vt + 0x4C))((uint32_t)self + SH(vt + 0x48), p);
        }
        if (func_8000650C(pads, 2, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 1);
            return 4;
        }
        if (func_8000650C(pads, 1, p) != 0) {
            func_8007AAAC(W(MGR + 0x2D894), 0x13);
            uint32_t sel = W(self + 0);
            if (sel == (uint32_t)(self + 0xAC)) return 7;
            if (sel == (uint32_t)(self + 0x13C)) return 8;
            if (sel == (uint32_t)(self + 0x1CC)) return 9;
            if (sel == (uint32_t)(self + 0x25C)) return 0x13;
            if (sel == (uint32_t)(self + 0x2EC)) return 0x15;
            if (sel == (uint32_t)(self + 0x37C)) return 0x12;
            if (sel == (uint32_t)(self + 0x40C)) return 0;
            if (sel == (uint32_t)(self + 0x49C)) return 4;
        }
    }
    return 6;
}
