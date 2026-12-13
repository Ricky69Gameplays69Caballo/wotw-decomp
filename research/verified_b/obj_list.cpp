// A named-object list (0x8000A09C..0x8000A3E4): +0 next index to start (u8), +1 count (u8), +4 element array, +8
// vtable (0x80190860) whose factory (+8 adjust / +0xC function) creates each element. Elements carry a name (+0), a
// value (+4), an enabled flag (+0xC) and their own vtable (+0x10: delete +8, init +0x10, start +0x18, set +0x20,
// set-alt +0x28; each slot an int16 this-adjust followed by the function).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

typedef uint32_t (*Method)(uint32_t self, uint32_t arg);

static inline uint32_t vcall(uint32_t obj, uint32_t vt, uint32_t slot, uint32_t arg) {
    return ((Method)W(vt + slot + 4))(obj + H(vt + slot), arg);
}

extern "C" {
void func_800C6FF0(void *p);
void func_800C6FC8(void *p);
uint32_t func_800C6F80(uint32_t size);
int func_80082908(const char *a, const char *b);                // strcmp

uint8_t *func_8000A09C(uint8_t *self, uint32_t flags) {
    uint32_t s = (uint32_t)self;
    W(s + 8) = 0x80190860u;
    for (uint8_t i = 0; i < B(s + 1); i++) {
        uint32_t e = W(W(s + 4) + i * 4);
        if (e != 0)
            vcall(e, W(e + 0x10), 8, 3);
        W(W(s + 4) + i * 4) = 0;
    }
    if (W(s + 4) != 0)
        func_800C6FF0((void *)W(s + 4));
    if (flags & 1)
        func_800C6FC8(self);
    return self;
}

void func_8000A154(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    B(s) = 0;
    W(s + 4) = func_800C6F80(B(s + 1) * 4);
    for (uint8_t i = 0; i < B(s + 1); i++) {
        uint32_t vt = W(s + 8);
        W(W(s + 4) + i * 4) = ((uint32_t(*)(uint32_t))W(vt + 0xC))(s + H(vt + 8));
        uint32_t e = W(W(s + 4) + i * 4), evt = W(e + 0x10);
        ((uint32_t(*)(uint32_t))W(evt + 0x14))(e + H(evt + 0x10));
    }
}

uint32_t func_8000A1FC(uint8_t *self, const char *name) {
    uint32_t s = (uint32_t)self;
    for (uint8_t i = 0; i < B(s + 1); i++) {
        if (func_80082908((const char *)W(W(W(s + 4) + i * 4)), name) == 0) {
            uint32_t e = W(W(s + 4) + i * 4);
            if (W(e + 0xC) == 0)
                return 0;
            return W(e + 4);
        }
    }
    return 0;
}

uint32_t func_8000A28C(uint8_t *self, const char *name, uint32_t value) {
    uint32_t s = (uint32_t)self;
    for (uint8_t i = 0; i < B(s + 1); i++) {
        if (func_80082908((const char *)W(W(W(s + 4) + i * 4)), name) == 0) {
            uint32_t e = W(W(s + 4) + i * 4);
            if (W(e + 0xC) == 0)
                return 0;
            return vcall(e, W(e + 0x10), 0x20, value);
        }
    }
    return 0;
}

uint32_t func_8000A338(uint8_t *self, const char *name, uint32_t value) {
    uint32_t s = (uint32_t)self;
    for (uint8_t i = 0; i < B(s + 1); i++) {
        if (func_80082908((const char *)W(W(W(s + 4) + i * 4)), name) == 0) {
            uint32_t e = W(W(s + 4) + i * 4);
            if (W(e + 0xC) == 0)
                return 0;
            return vcall(e, W(e + 0x10), 0x28, value);
        }
    }
    return 0;
}

void func_8000A3E4(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    if (B(s) >= B(s + 1))
        return;
    uint32_t e = W(W(s + 4) + B(s) * 4);
    vcall(e, W(e + 0x10), 0x18, W(e));
    uint32_t fe = W(MGR + 0x518);
    B(fe + 0x433) = B(fe + 0x433) + 1;
    B(s) = B(s) + 1;
}
}
