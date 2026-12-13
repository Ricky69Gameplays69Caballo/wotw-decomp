// libstdc++ / GCC 2.95 type_info getters (__tf* functions) for the exception classes, each building its type_info
// object on first use: the roots 0x80259F4C / 0x80259F54 are __class_type_info (0x800C9C44 with their names), the rest
// __si_type_info (0x800C9C24 with name and base type_info) -- some calling the root getters (0x800E4F90 / 0x800E5054),
// some with them expanded in place, and two levels deep for 0x80259324 / 0x80259330 (base 0x80259318). A vtable word
// of 0 means not built yet. Between them, destructors that just forward to type_info::~type_info (0x800C9BA4).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_800C9C44(uint32_t self, uint32_t name);                  // __class_type_info ctor
void func_800C9C24(uint32_t self, uint32_t name, uint32_t base);   // __si_type_info ctor
void func_800C9BA4(uint32_t self, uint32_t flags);                 // type_info::~type_info
uint32_t func_800E4F90(void);
uint32_t func_800E5054(void);

static inline uint32_t root(uint32_t obj, uint32_t name) {
    if (W(obj) == 0)
        func_800C9C44(obj, name);
    return obj;
}
static inline uint32_t si(uint32_t obj, uint32_t name, uint32_t base) {
    if (W(obj) == 0)
        func_800C9C24(obj, name, base);
    return obj;
}
static inline uint32_t tf_318(void) {
    if (W(0x80259318u) == 0) {
        root(0x80259F54u, 0x800FA1E0u);
        func_800C9C24(0x80259318u, 0x800FA208u, 0x80259F54u);
    }
    return 0x80259318u;
}

uint32_t func_800E4F90(void) {
    return root(0x80259F4Cu, 0x800FA1B8u);
}

uint32_t func_800E4FDC(void) {
    if (W(0x802592F4u) == 0) {
        root(0x80259F4Cu, 0x800FA1B8u);
        func_800C9C24(0x802592F4u, 0x800FA1C4u, 0x80259F4Cu);
    }
    return 0x802592F4u;
}

uint32_t func_800E5054(void) {
    return root(0x80259F54u, 0x800FA1E0u);
}

uint32_t func_800E5170(void) {
    return tf_318();
}

uint32_t func_800E5208(void) {
    if (W(0x80259324u) == 0) {
        tf_318();
        func_800C9C24(0x80259324u, 0x800FA21Cu, 0x80259318u);
    }
    return 0x80259324u;
}

uint32_t func_800E52CC(void) {
    if (W(0x80259330u) == 0) {
        tf_318();
        func_800C9C24(0x80259330u, 0x800FA230u, 0x80259318u);
    }
    return 0x80259330u;
}

uint32_t func_800E50A0(void) {
    if (W(0x80259300u) == 0) {
        func_800E4F90();
        func_800C9C24(0x80259300u, 0x800FA1ECu, 0x80259F4Cu);
    }
    return 0x80259300u;
}

uint32_t func_800E50F8(void) {
    if (W(0x8025930Cu) == 0) {
        func_800E4F90();
        func_800C9C24(0x8025930Cu, 0x800FA1F8u, 0x80259F4Cu);
    }
    return 0x8025930Cu;
}

uint32_t func_800E5390(void) {
    if (W(0x8025933Cu) == 0) {
        func_800E5054();
        func_800C9C24(0x8025933Cu, 0x800FA294u, 0x80259F54u);
    }
    return 0x8025933Cu;
}

uint32_t func_800E5408(void) {
    if (W(0x80259348u) == 0) {
        func_800E5054();
        func_800C9C24(0x80259348u, 0x800FA2ACu, 0x80259F54u);
    }
    return 0x80259348u;
}

uint32_t func_800E5480(void) {
    if (W(0x80259354u) == 0) {
        func_800E5054();
        func_800C9C24(0x80259354u, 0x800FA2C0u, 0x80259F54u);
    }
    return 0x80259354u;
}

uint32_t func_800E54F8(void) {
    if (W(0x80259360u) == 0) {
        func_800E5054();
        func_800C9C24(0x80259360u, 0x800FA2D8u, 0x80259F54u);
    }
    return 0x80259360u;
}

uint32_t func_800E5570(void) {
    if (W(0x8025936Cu) == 0) {
        func_800E5054();
        func_800C9C24(0x8025936Cu, 0x800FA2ECu, 0x80259F54u);
    }
    return 0x8025936Cu;
}

uint32_t func_800E55E8(void) {
    if (W(0x80259378u) == 0) {
        func_800E5054();
        func_800C9C24(0x80259378u, 0x800FA300u, 0x80259F54u);
    }
    return 0x80259378u;
}

uint32_t func_800E5660(void) {
    if (W(0x80259384u) == 0) {
        func_800E5054();
        func_800C9C24(0x80259384u, 0x800FA314u, 0x80259F54u);
    }
    return 0x80259384u;
}

void func_800E5150(uint32_t self, uint32_t flags) {
    func_800C9BA4(self, flags);
}

void func_800E51E8(uint32_t self, uint32_t flags) {
    func_800C9BA4(self, flags);
}

void func_800E52AC(uint32_t self, uint32_t flags) {
    func_800C9BA4(self, flags);
}

void func_800E5370(uint32_t self, uint32_t flags) {
    func_800C9BA4(self, flags);
}

void func_800E53E8(uint32_t self, uint32_t flags) {
    func_800C9BA4(self, flags);
}

void func_800E5460(uint32_t self, uint32_t flags) {
    func_800C9BA4(self, flags);
}

void func_800E54D8(uint32_t self, uint32_t flags) {
    func_800C9BA4(self, flags);
}

void func_800E5550(uint32_t self, uint32_t flags) {
    func_800C9BA4(self, flags);
}

void func_800E55C8(uint32_t self, uint32_t flags) {
    func_800C9BA4(self, flags);
}

void func_800E5640(uint32_t self, uint32_t flags) {
    func_800C9BA4(self, flags);
}
}
