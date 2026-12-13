// GCC 2.95 libstdc++ RTTI (0x800C9C44..0x800C9F28). type_info objects are { name, vptr, ... }; virtual calls go through
// GCC 2.95 vtable entries { s16 delta, s16 index, fn } (dcast is the entry at +0x10). Functions:
//   0x800C9C44 __user_type_info-style constructor, 0x800C9C60 __user_type_info::dcast, 0x800C9C9C __si_type_info::dcast,
//   0x800C9D1C __class_type_info::dcast (multiple / virtual bases with ambiguity resolution), 0x800C9EC0 / 0x800C9EF4
//   deleting destructors.
#include <stdint.h>
extern "C" {

typedef void *(*DcastFn)(void *self, void *target, int sub, void *obj, void *subtype, void *subobj);

int func_800C9BD8(void *a, void *b);     // type_info::operator==
void func_800C6FC8(void *p);             // operator delete

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define SH(p, off) (*(int16_t *)((uint8_t *)(p) + (off)))

static inline void *vdcast(void *t, void *target, int sub, void *obj, void *subtype, void *subobj) {
    uint8_t *vt = (uint8_t *)W(t, 4);
    return ((DcastFn)W(vt, 0x14))((uint8_t *)t + SH(vt, 0x10), target, sub, obj, subtype, subobj);
}

void func_800C9C44(uint32_t *ti, uint32_t name) {
    if (!ti) return;
    ti[0] = name;
    ti[1] = 0x80191B98u;
}

void *func_800C9C60(void *self, void *target, int sub, void *obj) {
    return func_800C9BD8(self, target) ? obj : 0;
}

void *func_800C9C9C(void *self, void *target, int sub, void *obj, void *subtype, void *subobj) {
    if (func_800C9BD8(self, target)) return obj;
    return vdcast((void *)W(self, 8), target, sub, obj, subtype, subobj);
}

void *func_800C9D1C(void *self, void *target, int sub, void *obj, void *subtype, void *subobj) {
    void *match = 0;
    uint32_t i;

    if (func_800C9BD8(self, target)) return obj;
    for (i = 0; i < W(self, 0xC); i++) {
        uint8_t *bases = (uint8_t *)W(self, 8);
        uint32_t info;
        void *p, *res;
        if (sub && (W(bases + i * 8, 4) & 3) != 1) continue;     // only public bases
        info = W(bases + i * 8, 4);
        p = (uint8_t *)obj + (info >> 3);
        if (info & 4) p = (void *)W(obj, info >> 3);            // virtual base
        res = vdcast((void *)W(bases, i * 8), target, sub, p, subtype, subobj);
        if (!res) continue;
        if (!match) {
            match = res;
            continue;
        }
        if (match == res) continue;
        if (!subtype) return 0;
        {
            void *r1 = vdcast(target, subtype, 1, match, 0, 0);
            void *r2 = vdcast(target, subtype, 1, res, 0, 0);
            if (r1 == r2) return 0;
            if (r1 == subobj) continue;
            if (r2 != subobj) return 0;
            match = res;
        }
    }
    return match;
}

void func_800C9EC0(uint32_t *self, uint32_t flags) {
    self[0] = 0x80191B38u;
    if (flags & 1) func_800C6FC8(self);
}

void func_800C9EF4(uint32_t *self, uint32_t flags) {
    self[0] = 0x80191B38u;
    if (flags & 1) func_800C6FC8(self);
}
}
