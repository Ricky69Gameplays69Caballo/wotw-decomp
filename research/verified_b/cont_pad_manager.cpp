// Controller manager (CONT_Main, 0x80006238..0x800069A4): the pad object constructor (vtable 0x801906D0, 30 button
// slots), the manager (vtable 0x80190770; +0 pad array, +4 counter, +8 pad count, +0xC / +0x10 / +0x14 settings)
// over the four static pads at 0x80192E40 (0x180 bytes each), and the queries that forward to each pad's vtable:
// readiness, update, flag counting, button press / hold / release masks on the current (+0xCC) and previous (+0xCE)
// button words, analogue values, rumble and connection state, plus the static pad array setup / teardown.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define UH(a) (*(volatile uint16_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define PADS 0x80192E40u
#define PAD(m, i) W(W(m) + (i) * 4)

typedef uint32_t (*Slot)(uint32_t self, uint32_t a);
typedef float (*FSlot)(uint32_t self, uint32_t a);

static inline uint32_t vcall(uint32_t obj, uint32_t slot, uint32_t arg) {
    uint32_t vt = W(obj + 0xE4);
    return ((Slot)W(vt + slot + 4))(obj + H(vt + slot), arg);
}

extern "C" {
uint32_t func_800C6F80(uint32_t size);
void func_800C6FF0(void *p);
void func_800C6FC8(void *p);
void func_80006C2C(void *mgr);
void func_800069D0(uint32_t pad);

uint8_t *func_80006238(uint8_t *pad) {
    uint32_t p = (uint32_t)pad;
    W(p + 0xE4) = 0x801906D0u;
    W(p) = 0xFFFFFFFF;
    W(p + 0xD4) = 0;
    W(p + 0xB8) = 0;
    W(p + 0xBC) = 0;
    W(p + 0xC0) = 0;
    W(p + 0xC4) = 0;
    W(p + 0xD0) = 0;
    for (int i = 0; i < 0x1E; i++) {
        UH(p + 4 + i * 2) = 0;
        W(p + 0x40 + i * 4) = 0xFFFFFFFF;
    }
    W(p + 0xE0) = 0;
    W(p + 0xD8) = 0;
    W(p + 0xDC) = 0;
    return pad;
}

int func_800063B0(uint8_t *mgr) {
    uint32_t m = (uint32_t)mgr;
    int ok = 1;
    for (int i = 0; i < (int)W(m + 8); i++) {
        int r = vcall(PAD(m, i), 0x10, i);
        ok = (ok != 0) & (r != 0);
    }
    return ok;
}

uint8_t *func_800062B0(uint8_t *mgr) {
    uint32_t m = (uint32_t)mgr;
    W(m + 8) = 4;
    W(m + 4) = 0;
    W(m + 0x18) = 0x80190770u;
    W(m) = func_800C6F80(0x10);
    uint32_t pad = PADS;
    for (int i = 0; i < (int)W(m + 8); i++, pad += 0x180)
        W(W(m) + i * 4) = pad;
    W(m + 0x14) = 0;
    W(m + 0xC) = 0;
    W(m + 0x10) = 0;
    func_800063B0(mgr);
    return mgr;
}

void func_80006358(uint8_t *mgr, uint32_t flags) {
    uint32_t m = (uint32_t)mgr;
    W(m + 0x18) = 0x80190770u;
    if (W(m) != 0)
        func_800C6FF0((void *)W(m));
    if (flags & 1)
        func_800C6FC8(mgr);
}

void func_80006450(uint8_t *mgr) {
    uint32_t m = (uint32_t)mgr;
    func_80006C2C(mgr);
    for (int i = 0; i < (int)W(m + 8); i++) {
        uint32_t pad = PAD(m, i), vt = W(pad + 0xE4);
        ((void (*)(uint32_t))W(vt + 0x3C))(pad + H(vt + 0x38));
    }
}

uint32_t func_800064C4(uint8_t *mgr, uint32_t mask) {
    uint32_t m = (uint32_t)mgr;
    int n = W(m + 8);
    W(m + 4) = 0;
    for (int i = 0; i < n; i++)
        if (W(PAD(m, i) + 0xD4) & mask)
            W(m + 4) = W(m + 4) + 1;
    return W(m + 4);
}

uint32_t func_8000650C(uint8_t *mgr, int button, int pad) {
    if (button > 0x1D)
        return 0;
    return vcall(PAD((uint32_t)mgr, pad), 0x40, button);
}

uint32_t func_8000655C(uint8_t *mgr, int button, int pad) {
    if (button > 0x1D)
        return 0;
    return vcall(PAD((uint32_t)mgr, pad), 0x48, button);
}

uint32_t func_800065AC(uint8_t *mgr, int button, int pad) {
    if (button > 0x1D)
        return 0;
    return vcall(PAD((uint32_t)mgr, pad), 0x50, button);
}

float func_800065FC(uint8_t *mgr, int button, int pad) {
    if (button > 0x1D)
        return F(0x800EECA8u);
    uint32_t p = PAD((uint32_t)mgr, pad), vt = W(p + 0xE4);
    return ((FSlot)W(vt + 0x64))(p + H(vt + 0x60), button);
}

void func_80006650(uint8_t *mgr, uint32_t v) {
    uint32_t m = (uint32_t)mgr;
    W(m + 0xC) = v;
    for (int i = 0; i < (int)W(m + 8); i++)
        W(PAD(m, i) + 0xC4) = v;
}

void func_8000668C(uint8_t *mgr, uint32_t v) {
    uint32_t m = (uint32_t)mgr;
    W(m + 0x10) = v;
    for (int i = 0; i < (int)W(m + 8); i++)
        W(PAD(m, i) + 0xC8) = v;
}

int func_800066C8(uint8_t *mgr, int pad) {
    return W(PAD((uint32_t)mgr, pad) + 0xD0) != 0;
}

uint32_t func_800066EC(uint8_t *mgr, uint32_t a, int pad) {
    return vcall(PAD((uint32_t)mgr, pad), 0x70, a);
}

uint32_t func_8000672C(uint8_t *mgr, uint32_t a, int pad) {
    return vcall(PAD((uint32_t)mgr, pad), 0x90, a);
}

void func_8000676C(uint8_t *mgr, uint32_t v) {
    uint32_t m = (uint32_t)mgr;
    W(m + 0x14) = v;
    for (int i = 0; i < (int)W(m + 8); i++) {
        if (W(m + 0x14) == 0) {
            vcall(PAD(m, i), 0x70, 0);
            vcall(PAD(m, i), 0x90, 0);
        }
        vcall(PAD(m, i), 0x68, W(m + 0x14));
    }
}

uint32_t func_80006838(uint8_t *mgr, uint32_t mask, int pad) {
    uint32_t p = PAD((uint32_t)mgr, pad);
    return (mask & UH(p + 0xCC)) & (mask & ~(uint32_t)UH(p + 0xCE));
}

uint32_t func_8000685C(uint8_t *mgr, uint32_t mask, int pad) {
    uint32_t p = PAD((uint32_t)mgr, pad);
    return UH(p + 0xCC) & UH(p + 0xCE) & mask;
}

uint32_t func_8000687C(uint8_t *mgr, uint32_t mask, int pad) {
    return UH(PAD((uint32_t)mgr, pad) + 0xCC) & mask;
}

uint32_t func_80006894(uint8_t *mgr, uint32_t mask, int pad) {
    uint32_t p = PAD((uint32_t)mgr, pad);
    return (mask & ~(uint32_t)UH(p + 0xCC)) & (mask & UH(p + 0xCE));
}

uint32_t func_800068B8(uint8_t *mgr, int pad) {
    return UH(PAD((uint32_t)mgr, pad) + 0xCC);
}

void func_800068CC(int construct, int id) {
    if (id != 0xFFFF)
        return;
    if (construct) {
        uint32_t p = PADS;
        for (int k = 0; k < 4; k++, p += 0x180)
            func_800069D0(p);
    } else {
        uint32_t p = PADS + 0x600;
        do {
            p -= 0x180;
            vcall(p, 8, 0);
        } while (p != PADS);
    }
}

void func_80006978(void) {
    func_800068CC(1, 0xFFFF);
}

void func_800069A4(void) {
    func_800068CC(0, 0xFFFF);
}
}
