// libstdc++ (GCC 2.95) standard stream teardown (0x800D2A2C, run by the last ios_base::Init): for the istream at
// 0x80245D98 and the ostreams at 0x80245E08 / 0x80245E70 / 0x80245ED8 (whose first word is the ios virtual base) it
// clears the exception mask (+0x10) and sets badbit when there is no buffer, detaches each buffer with rdbuf(0)
// (0x800D6B68) and deletes it through its virtual deleting destructor (thunk vtable +0xD0, slot +8), then runs each
// ios destructor through the vtable at ios+0x54 (slot +8, flag 2) and drops the locale count 0x80259964, cleaning up
// the locale bootstrap (0x800D3FF0) on the last one. Also a named-facet-style object with a string member: its
// constructor (0x800D2C3C: vtable 0x80191F40 at +0x18, string(name) at +8 through 0x800ADBC4) and deleting destructor
// (0x800D2E88: storage at +8 released to operator delete above 0x80 bytes or the node allocator), and the empty
// functions 0x800D2EF8 / 0x800D2EFC / 0x800D2F00. 0x800D2F04 fills the SDA slot pairs 0x80259F18.. / 0x80259F5C.. with
// 8..19.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define LOCREFS (*(volatile int32_t *)0x80259964u)

typedef void (*VFn)(uint32_t self, int flags);

extern "C" {
uint32_t func_800D6B68(uint32_t ios, uint32_t sb);                       // basic_ios::rdbuf(sb), returns the old one
void func_800D3FF0(void);                                                // locale bootstrap cleanup
uint32_t func_80088140(void);                                            // __get_eh_context
uint32_t func_800ADBC4(uint32_t self, uint32_t s, uint32_t alloc);       // string(const char *, alloc)
void func_800C6FC8(uint32_t p);                                          // operator delete
void func_800ACF24(uint32_t p, uint32_t n);                              // node allocator deallocate

static inline void vcall(uint32_t obj, uint32_t vt, int flags) {
    ((VFn)W(vt + 0xC))(obj + (int16_t)(W(vt + 8) >> 16), flags);
}

static inline void close_state(uint32_t ios) {
    uint32_t sb = W(ios + 0x5C);
    W(ios + 0x10) = 0;
    uint32_t st = W(ios + 4);
    if (sb == 0)
        st |= 1;
    W(ios + 4) = st;
}

static inline void drop_buf(uint32_t obj) {
    uint32_t sb = func_800D6B68(W(obj), 0);
    if (sb)
        vcall(sb, W(sb + 0xD0), 3);
}

static inline void destroy_ios(uint32_t obj) {
    uint32_t ios = W(obj);
    vcall(ios, W(ios + 0x54), 2);
}

void func_800D2A2C(void) {
    close_state(W(0x80245D98u));
    close_state(W(0x80245E08u));
    close_state(W(0x80245E70u));
    close_state(W(0x80245ED8u));
    drop_buf(0x80245D98u);
    drop_buf(0x80245E08u);
    drop_buf(0x80245E70u);
    drop_buf(0x80245ED8u);
    destroy_ios(0x80245D98u);
    destroy_ios(0x80245E08u);
    destroy_ios(0x80245E70u);
    destroy_ios(0x80245ED8u);
    if (--LOCREFS == 0)
        func_800D3FF0();
}

uint32_t func_800D2C3C(uint32_t self, uint32_t name) {
    func_80088140();
    volatile uint8_t alloc[4];
    W(self + 0x18) = 0x80191F40u;
    func_800ADBC4(self + 8, name, (uint32_t)alloc);
    return self;
}

void func_800D2E88(uint32_t self, uint32_t flags) {
    W(self + 0x18) = 0x80191F40u;
    uint32_t p = W(self + 8);
    uint32_t n = W(self + 0x14) - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
    if (flags & 1)
        func_800C6FC8(self);
}

void func_800D2EF8(void) {}
void func_800D2EFC(void) {}
void func_800D2F00(void) {}

void func_800D2F04(void) {
    W(0x80259F18u) = 8;
    W(0x80259F5Cu) = 9;
    W(0x80259F1Cu) = 10;
    W(0x80259F60u) = 11;
    W(0x80259F20u) = 12;
    W(0x80259F64u) = 13;
    W(0x80259F24u) = 14;
    W(0x80259F68u) = 15;
    W(0x80259F28u) = 16;
    W(0x80259F6Cu) = 17;
    W(0x80259F2Cu) = 18;
    W(0x80259F70u) = 19;
}
}
