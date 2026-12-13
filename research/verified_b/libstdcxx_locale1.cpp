// GNU libstdc++ (GCC 2.95-era, thunk-style vtables: each slot is {s16 delta, s16 pad, fn}) small locale /
// ios_base::Init helpers at 0x800D3EFC..0x800D4238. The classic locale implementation pointer lives in SDA -0x7A40,
// the ios_base::Init reference count in SDA -0x7A3C. A locale::_Impl's vtable pointer is at +0x18; slot +0x10/+0x14 is
// add-reference, slot +0x18/+0x1C is remove-reference.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef void (*Fn)(uint32_t self);

extern "C" {
void func_800C6FC8(uint32_t p);      // operator delete
void func_800D2F04(void);            // locale::classic() setup helper
uint32_t func_800D2F78(void);        // builds the classic locale implementation
void func_800D2F00(void);            // throws bad_cast

static inline void vcall(uint32_t obj, uint32_t slot) {
    uint32_t vt = W(obj + 0x18);
    ((Fn)W(vt + slot + 4))(obj + SH(vt + slot));
}

void func_800D3EFC(uint32_t self, uint32_t flags) {   // facet-holder destructor: reset vtable at +0xC
    W(self + 0xC) = 0x80191F68u;
    if (flags & 1)
        func_800C6FC8(self);
}

void func_800D3FC8(void) {   // ios_base::Init first-time initialisation
    func_800D2F04();
    SDA(0x7A40) = func_800D2F78();
}

void func_800D3FF0(void) {   // ios_base::Init last-time teardown: drop the classic locale
    vcall(SDA(0x7A40), 0x18);
}

uint32_t func_800D3F30(uint32_t self) {   // ios_base::Init::Init
    uint32_t n = SDA(0x7A3C) + 1;
    SDA(0x7A3C) = n;
    if (n == 1)
        func_800D3FC8();
    return self;
}

void func_800D3F74(uint32_t self, uint32_t flags) {   // ios_base::Init::~Init
    uint32_t n = SDA(0x7A3C) - 1;
    SDA(0x7A3C) = n;
    if (n == 0)
        func_800D3FF0();
    if (flags & 1)
        func_800C6FC8(self);
}

uint32_t func_800D4028(uint32_t self) {   // locale::locale(): share the classic implementation
    W(self) = 0;
    uint32_t impl = SDA(0x7A40);
    vcall(impl, 0x10);
    W(self) = impl;
    return self;
}

void func_800D407C(uint32_t self, uint32_t impl) {   // locale::locale(_Impl*)
    W(self) = impl;
}

uint32_t func_800D4084(uint32_t self, uint32_t other) {   // locale::locale(const locale&)
    W(self) = 0;
    uint32_t impl = W(other);
    vcall(impl, 0x10);
    W(self) = impl;
    return self;
}

void func_800D40D8(uint32_t self, uint32_t flags) {   // locale::~locale
    vcall(W(self), 0x18);
    if (flags & 1)
        func_800C6FC8(self);
}

uint32_t func_800D4130(uint32_t self, uint32_t other) {   // locale::operator=
    if (W(self) != W(other)) {
        vcall(W(self), 0x18);
        uint32_t impl = W(other);
        vcall(impl, 0x10);
        W(self) = impl;
    }
    return self;
}

uint32_t func_800D41A8(uint32_t loc, uint32_t id) {   // has_facet-style lookup: facet pointer or 0
    uint32_t impl = W(loc);
    uint32_t i = W(id);
    if (i < W(impl + 4))
        return W(W(impl) + i * 4);
    return 0;
}

uint32_t func_800D41D4(uint32_t loc, uint32_t id) {   // use_facet-style lookup: throws bad_cast when missing
    uint32_t impl = W(loc);
    uint32_t i = W(id);
    uint32_t f = i < W(impl + 4) ? W(W(impl) + i * 4) : 0;
    if (f == 0)
        func_800D2F00();
    return f;
}

uint32_t func_800D4230(void) {
    return 0x802613A0u - 0x7498;
}
}
