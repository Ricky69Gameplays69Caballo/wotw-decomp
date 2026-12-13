// Front-end team setup screen cursor grid (0x8001FE7C move, 0x80020130 refresh, 0x80020234 highlight). Each player
// has a cursor (column W(+0x641C + p * 4) 0..3, row W(+0x642C + p * 4) 0..5) on the 6 x 4 control grid at 0x800F2368
// (control ids, -1 = no control). Left / right wrap and skip up to two empty cells; up / down wrap, and moving up
// onto an empty cell jumps to the bottom row while moving down onto one skips it.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SW(a) (*(volatile int32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define GRID(row, col) (*(volatile int32_t *)(0x800F2368u + ((col) << 2) + ((row) << 4)))

extern "C" {
int func_800066C8(uint32_t pads, int pad);                             // pad connected
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_8007AAAC(uint32_t bank, int sound);
void func_800204AC(uint8_t *self, int p);
}

typedef void (*ChoiceFn)(uint32_t self, uint8_t *control, int k);

extern "C" void func_8001FE7C(uint8_t *self, int p) {
    uint32_t pads = W(MGR + 0x4FC);
    if (func_800066C8(pads, p) != 1)
        return;
    if (func_8000650C(pads, 3, p) == 0 && func_8000650C(pads, 4, p) == 0 && func_8000650C(pads, 6, p) == 0 &&
        func_8000650C(pads, 5, p) == 0)
        return;
    func_8007AAAC(W(MGR + 0x2D894), 5);
    uint32_t col = (uint32_t)(self + 0x641C + p * 4), row = (uint32_t)(self + 0x642C + p * 4);
    int r;
    if ((r = func_8000650C(pads, 3, p)) != 0) {
        int c = SW(col) - 1;
        SW(col) = c;
        if (c == -1)
            SW(col) = 3;
        c = SW(col);
        if (GRID(SW(row), c) == -1) {
            c = c - 1;
            SW(col) = c;
            if (GRID(SW(row), c) == -1)
                SW(col) = c - 1;
        }
    } else if (func_8000650C(pads, 4, p) != 0) {
        int c = SW(col) + 1;
        SW(col) = c;
        if (c == 4)
            SW(col) = r;
        c = SW(col);
        if (GRID(SW(row), c) == -1) {
            c = c + 1;
            SW(col) = c;
            if (GRID(SW(row), c) == -1)
                SW(col) = c + 1;
        }
    } else if ((r = func_8000650C(pads, 5, p)) != 0) {
        int n = SW(row) - 1;
        SW(row) = n;
        if (n == -1 || GRID(n, SW(col)) == -1)
            SW(row) = 5;
    } else if (func_8000650C(pads, 6, p) != 0) {
        int n = SW(row) + 1;
        SW(row) = n;
        if (n == 6)
            SW(row) = r;
        n = SW(row);
        if (GRID(n, SW(col)) == -1)
            SW(row) = n + 1;
    }
}

extern "C" void func_80020234(uint8_t *self, int p) {
    static const uint16_t control[23] = {0, 0x20, 0x8AC, 0x2E9C, 0x330C, 0x377C, 0x119C, 0x2F2C, 0x339C, 0x3A38,
                                         0x1A8C, 0x2FBC, 0x342C, 0x3CF4, 0x13C, 0x237C, 0x304C, 0x34BC, 0x3FB0,
                                         0x426C, 0x49AC, 0x50EC, 0x582C};
    int id = GRID(SW(self + 0x642C + p * 4), SW(self + 0x641C + p * 4));
    if (id < 1 || id > 22)
        return;
    uint32_t vt = W(self + 0x1C);
    ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), self + control[id], (uint8_t)p);
}

extern "C" void func_80020130(uint8_t *self, int p) {
    if (func_800066C8(W(MGR + 0x4FC), p) != 1)
        return;
    if (func_8000650C(W(MGR + 0x4FC), 3, p) != 0 || func_8000650C(W(MGR + 0x4FC), 4, p) != 0 ||
        func_8000650C(W(MGR + 0x4FC), 6, p) != 0 || func_8000650C(W(MGR + 0x4FC), 5, p) != 0)
        func_80020234(self, p);
    for (int i = 0; i <= 3; i++)
        if (func_800066C8(W(MGR + 0x4FC), i) == 1)
            func_80020234(self, i);
    func_800204AC(self, p);
}
