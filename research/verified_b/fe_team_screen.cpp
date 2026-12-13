// Front-end team setup screen: input (0x8001EA6C), render hook (0x8001EC98) and team assignment (0x8001ECD8).
// Each of the four player panels (+0x2F28 + i * 0x90: type 0 human, 1 / 2 CPU or off ..., +0x3398: chosen team)
// feeds the front-end config: players of type 2 are left out, the remaining teams are renumbered densely in order,
// member slots are given in panel order, and every member gets its character, colour, team-colour, panel index,
// chosen team and pad (CPU members pad 0x63; with the "own pad" mode the pad comes from the panel type - 3).
// While a warning box (+0x6454) is up only A (button 1) is read, which closes it.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FE W(MGR + 0x518)
#define PADS W(MGR + 0x4FC)

extern "C" {
void func_8000668C(uint32_t pads, int v);
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_8007AAAC(uint32_t bank, int sound);
void func_8001598C(uint32_t fe, int v);
void func_80014408(uint8_t *self);
int func_8001FACC(uint8_t *self);
int func_8001F840(uint8_t *self);                                      // validate, returns a warning id
void func_8001ECD8(uint8_t *self);
void func_800143B4(uint8_t *self);
void func_8001F698(uint8_t *self, int warning);
}

static inline void sound(int id) {
    func_8007AAAC(W(MGR + 0x2D894), id);
}

extern "C" int func_8001EA6C(uint8_t *self) {
    if (W(self + 0x6454) != 0) {
        func_8000668C(PADS, 0);
        if (func_8000650C(PADS, 1, 0) != 0 || func_8000650C(PADS, 1, 1) != 0 || func_8000650C(PADS, 1, 2) != 0 ||
            func_8000650C(PADS, 1, 3) != 0) {
            sound(0x13);
            W(self + 0x6454) = 0;
            func_8000668C(PADS, 1);
        }
        return 0xB;
    }
    func_8001598C(FE, 1);
    func_80014408(self);
    if (func_8001FACC(self) == 4)
        goto back;
    for (int i = 0; i <= 3; i++) {
        if (func_8000650C(PADS, 2, i) != 0) {
            sound(1);
            goto back;
        }
        if (func_8000650C(PADS, 0, i) == 0)
            continue;
        if ((uint32_t)(B(self + 0x2F28 + i * 0x90) - 1) <= 1) {
            W(self + 0x6454) = 1;
        } else {
            int warning = func_8001F840(self);
            W(self + 0x6454) = warning;
            if (warning == 0) {
                sound(0x13);
                func_8001ECD8(self);
                func_8000668C(PADS, 0);
                return W(FE + 0x5D0) != 0 ? 0xC : 0x10;
            }
        }
        sound(1);
    }
    return 0xB;
back:
    func_8000668C(PADS, 0);
    return 4;
}

extern "C" void func_8001EC98(uint8_t *self) {
    func_800143B4(self);
    int warning = W(self + 0x6454);
    if (warning != 0)
        func_8001F698(self, warning);
}

extern "C" void func_8001ECD8(uint8_t *self) {
    uint32_t fe = FE;
    uint8_t rec[24];            // per panel: character, type, team, colour, team colour, slot
    uint8_t count[4], next[4];
    for (int k = 0; k < 24; k++)
        rec[k] = 0;
    *(volatile uint32_t *)next = 0;
    *(volatile uint32_t *)count = 0;
    for (int i = 0; i < 4; i++) {
        uint8_t *r = rec + i * 6;
        r[0] = B(fe + 0x56B + i * 0x17);
        r[1] = B(self + 0x2F28 + i * 0x90);
        r[2] = B(self + 0x3398 + i * 0x90);
        r[3] = B(fe + 0x564 + i * 0x17);
        B(self + 0x643C + i * 6) = B(fe + 0x56B + i * 0x17);
        B(self + 0x643F + i * 6) = B(fe + 0x564 + i * 0x17);
        r[4] = B(fe + 0x568 + i * 0x17);
        B(self + 0x6440 + i * 6) = B(fe + 0x568 + i * 0x17);
    }
    if (B(self + 0xAC) == 0)
        for (int i = 3; i >= 0; i--)
            rec[i * 6 + 2] = i;
    for (int i = 0; i < 4; i++)
        if (rec[i * 6 + 1] != 2)
            count[rec[i * 6 + 2]]++;
    uint8_t teams = 0;
    for (int k = 0; k < 4; k++)
        if (count[k] != 0)
            teams++;
    for (int i = 0; i < 4; i++)
        if (rec[i * 6 + 1] != 2) {
            rec[i * 6 + 5] = next[rec[i * 6 + 2]];
            next[rec[i * 6 + 2]]++;
        }
    int dense = 0;
    for (int t = 0; t <= 3; t++) {
        int found = 0;
        for (int i = 0; i < 4; i++)
            if (rec[i * 6 + 1] != 2 && rec[i * 6 + 2] == t) {
                rec[i * 6 + 2] = dense;
                found = 1;
            }
        if (found)
            dense++;
    }
    int to = 0;
    for (int k = 0; k < 4; k++) {
        uint8_t c = count[k];
        if (c != 0) {
            count[to] = c;
            if (k > to)
                count[k] = 0;
            to++;
        }
    }
    uint8_t mode = B(self + 0xAC);
    if (mode <= 1)
        W(FE + 0x5CC) = 0;
    else if ((int8_t)mode == 2)
        W(fe + 0x5CC) = 1;
    B(fe + 0x5BC) = teams;
    B(fe + 0x5BE) = 4;
    for (int i = 0; i < 4; i++) {
        uint8_t *r = rec + i * 6;
        if (r[1] == 2)
            continue;
        uint32_t base = r[2] * 0x17;
        B(fe + 0x563 + base) = count[r[2]];
        uint32_t idx = r[5] + base;
        B(fe + 0x56B + idx) = r[0];
        B(fe + 0x564 + idx) = r[3];
        B(fe + 0x568 + idx) = r[4];
        B(fe + 0x571 + idx) = i;
        B(fe + 0x574 + idx) = B(self + 0x3398 + i * 0x90);
        if ((uint32_t)(r[1] - 1) <= 1) {
            B(fe + 0x560 + idx) = 1;
            B(fe + 0x56E + idx) = 0x63;
        } else {
            B(fe + 0x560 + idx) = 0;
            if (W(fe + 0x5CC) != 0)
                B(fe + 0x56E + idx) = B(self + 0x2F28 + i * 0x90) - 3;
            else
                B(fe + 0x56E + idx) = i;
        }
    }
}
