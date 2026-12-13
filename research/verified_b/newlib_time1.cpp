// newlib mktime's validate_structure (0x800E2648): normalise sec / min / hour / mon with div() (0x800E2C24), then walk
// mday back or forward across months using the month-length table 0x800FB4E8 and a February length updated whenever the
// year changes.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define DAYS_IN_MONTH 0x800FB4E8u

extern "C" {
void func_800E2C24(uint32_t ret, int32_t num, int32_t den);   // div

static inline int leap(int32_t y, int32_t yy1900) {
    return (y & 3) == 0 && (y % 100 != 0 || yy1900 % 400 == 0);
}

static inline void carry(uint32_t tm, uint32_t lo, uint32_t hi, int32_t base) {
    volatile int32_t res[2];
    func_800E2C24((uint32_t)res, (int32_t)W(tm + lo), base);
    int32_t r = res[1];
    W(tm + lo) = (uint32_t)r;
    W(tm + hi) = W(tm + hi) + res[0];
    if (r < 0) {
        W(tm + lo) = (uint32_t)(r + base);
        W(tm + hi) = W(tm + hi) - 1;
    }
}

void func_800E2648(uint32_t tm) {
    int32_t feb = 28;
    if (W(tm) > 59)
        carry(tm, 0, 4, 60);
    if (W(tm + 4) > 59)
        carry(tm, 4, 8, 60);
    if (W(tm + 8) > 23)
        carry(tm, 8, 0xC, 24);
    if ((int32_t)W(tm + 0x10) > 11)
        carry(tm, 0x10, 0x14, 12);
    int32_t y = (int32_t)W(tm + 0x14);
    if (leap(y, y + 0x76C))
        feb = 29;
    if ((int32_t)W(tm + 0xC) <= 0) {
        do {
            int32_t m = (int32_t)W(tm + 0x10) - 1;
            W(tm + 0x10) = (uint32_t)m;
            if (m == -1) {
                int32_t oy = (int32_t)W(tm + 0x14);
                W(tm + 0x10) = 11;
                W(tm + 0x14) = (uint32_t)(oy - 1);
                feb = leap(oy - 1, oy + 0x76B) ? 29 : 28;
            }
            int32_t mo = (int32_t)W(tm + 0x10);
            int32_t d = (int32_t)W(tm + 0xC) + (mo == 1 ? feb : (int32_t)W(DAYS_IN_MONTH + mo * 4));
            W(tm + 0xC) = (uint32_t)d;
        } while ((int32_t)W(tm + 0xC) <= 0);
        return;
    }
    for (;;) {
        int32_t mo = (int32_t)W(tm + 0x10);
        int32_t len = mo == 1 ? feb : (int32_t)W(DAYS_IN_MONTH + mo * 4);
        if ((int32_t)W(tm + 0xC) <= len)
            break;
        W(tm + 0xC) = (uint32_t)((int32_t)W(tm + 0xC) - len);
        int32_t nm = (int32_t)W(tm + 0x10) + 1;
        W(tm + 0x10) = (uint32_t)nm;
        if (nm == 12) {
            int32_t oy = (int32_t)W(tm + 0x14);
            W(tm + 0x10) = 0;
            W(tm + 0x14) = (uint32_t)(oy + 1);
            feb = leap(oy + 1, oy + 0x76D) ? 29 : 28;
        }
    }
}
}
