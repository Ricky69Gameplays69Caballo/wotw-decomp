// newlib mktime (0x800E299C) without time-zone handling and div (0x800E2C24). mktime normalises the structure
// (0x800E2648), computes the day of the year from the cumulative table 0x800FB518, rejects years outside +-10000 of
// 1900, counts days from 1970 year by year, sets tm_yday / tm_wday and returns seconds. div returns {quot, rem} with
// the remainder carrying the dividend's sign.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define DAYS_BEFORE 0x800FB518u

extern "C" {
void func_800E2648(uint32_t tm);   // validate_structure

static inline int leap(int32_t y) {
    return (y & 3) == 0 && (y % 100 != 0 || (y + 0x76C) % 400 == 0);
}

int32_t func_800E299C(uint32_t tm) {   // mktime
    func_800E2648(tm);
    int32_t mon = (int32_t)W(tm + 0x10);
    int32_t tim = (int32_t)W(tm) + (int32_t)W(tm + 4) * 60 + (int32_t)W(tm + 8) * 3600;
    int32_t days = (int32_t)W(tm + 0xC) - 1 + (int32_t)W(DAYS_BEFORE + mon * 4);
    if (mon > 1 && leap((int32_t)W(tm + 0x14)))
        days++;
    int32_t year = (int32_t)W(tm + 0x14);
    W(tm + 0x1C) = (uint32_t)days;
    if ((uint32_t)(year + 10000) > 20000)
        return -1;
    if (year > 70) {
        for (int32_t y = 70; y < year; y++)
            days += leap(y) ? 366 : 365;
    } else if (year <= 69) {
        int32_t y = 69;
        for (; y > year; y--)
            days -= leap(y) ? 366 : 365;
        days -= leap(y) ? 366 : 365;
    }
    int32_t wd = (days + 4) % 7;
    W(tm + 0x18) = (uint32_t)wd;
    if (wd < 0)
        W(tm + 0x18) = (uint32_t)(wd + 7);
    return tim + days * 86400;
}

void func_800E2C24(uint32_t ret, int32_t num, int32_t den) {   // div
    int32_t q = num / den;
    int32_t r = num - q * den;
    if (num >= 0) {
        if (r < 0) {
            q++;
            r -= den;
        }
    } else if (r > 0) {
        q--;
        r += den;
    }
    W(ret) = (uint32_t)q;
    W(ret + 4) = (uint32_t)r;
}
}
