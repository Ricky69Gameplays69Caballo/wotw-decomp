// libstdc++ (GCC 2.95) standard stream construction (0x800D1F44, run by the first ios_base::Init). After the locale
// bootstrap (0x800D3FC8, once per count at 0x80259964) it constructs the istream at 0x80245D98 in place (virtual base
// pointer -> +8, ios ctor 0x800D7048, vtable 0x80191D10, gcount 0, init with no buffer) and the three ostreams at
// 0x80245E08 / 0x80245E70 / 0x80245ED8 through 0x800E56B8 (in-charge, no buffer). With stdio sync on (0x8025993C) each
// gets a new 0xD8-byte stdio_filebuf (0x800D7A58) on stdin / stdout / stderr / stderr from _impure_ptr with the input
// (0x80192118) or output (0x80192098) thunk vtable at +0xD0; otherwise the descriptor-based filebufs from 0x800D1CE0 --
// all four installed into the istream's ios, as linked here. Finally the istream is tied to the first ostream and the
// second gets unitbuf. The setjmp EH frames are stack-only.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define IMPURE (*(volatile uint32_t *)0x802594CCu)
#define LOCREFS (*(volatile int32_t *)0x80259964u)
#define SYNC (*(volatile uint32_t *)0x8025993Cu)
#define CIN 0x80245D98u

extern "C" {
uint32_t func_80088140(void);                                    // __get_eh_context
void func_800D3FC8(void);                                        // locale bootstrap
void func_800D7048(uint32_t ios);                                // basic_ios constructor
void func_800D6F38(uint32_t ios, uint32_t sb);                   // basic_ios::init
uint32_t func_800E56B8(uint32_t self, int in_charge, uint32_t sb);   // ostream constructor
uint32_t func_800C6F38(uint32_t n);                              // operator new
void func_800D7A58(uint32_t self, uint32_t fp);                  // stdio_filebuf constructor
uint32_t func_800D1CE0(uint32_t fp, uint32_t mode);              // filebuf for a FILE

static inline void stdio_buf(uint32_t ios, uint32_t fp, uint32_t vt) {
    uint32_t p = func_800C6F38(0xD8);
    func_800D7A58(p, fp);
    W(p + 0xD0) = vt;
    func_800D6F38(ios, p);
}

void func_800D1F44(void) {
    func_80088140();
    if (++LOCREFS == 1)
        func_800D3FC8();
    W(CIN) = CIN + 8;
    func_800D7048(CIN + 8);
    W(W(CIN) + 0x54) = 0x80191D10u;
    W(CIN + 4) = 0;
    func_800D6F38(W(CIN), 0);
    uint32_t o1 = func_800E56B8(0x80245E08u, 1, 0);
    uint32_t o2 = func_800E56B8(0x80245E70u, 1, 0);
    uint32_t o3 = func_800E56B8(0x80245ED8u, 1, 0);
    if (SYNC != 0) {
        stdio_buf(W(CIN), W(IMPURE + 4), 0x80192118u);
        stdio_buf(W(o1), W(IMPURE + 8), 0x80192098u);
        stdio_buf(W(o2), W(IMPURE + 0xC), 0x80192098u);
        stdio_buf(W(o3), W(IMPURE + 0xC), 0x80192098u);
    } else {
        uint32_t ios = W(CIN);
        func_800D6F38(ios, func_800D1CE0(W(IMPURE + 4), 8));
        ios = W(CIN);
        func_800D6F38(ios, func_800D1CE0(W(IMPURE + 8), 0x10));
        ios = W(CIN);
        func_800D6F38(ios, func_800D1CE0(W(IMPURE + 0xC), 0x10));
        ios = W(CIN);
        func_800D6F38(ios, func_800D1CE0(W(IMPURE + 0xC), 0x10));
    }
    W(W(CIN) + 0x60) = o1;
    W(W(o2)) = W(W(o2)) | 0x2000;
}
}
