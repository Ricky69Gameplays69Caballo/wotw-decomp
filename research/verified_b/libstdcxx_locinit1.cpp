// libstdc++ (GCC 2.95) static construction of the classic locale's facets (0x800D2F78). In order: the named object at
// 0x80245F50 (0x800D2C3C with the name at 0x800FA37C, then vtable 0x8019065C and the word from 0x80259940 at +4),
// ctype<char> at 0x80245F80 (0x800D8524(table 0, del 0, refs 1)), plain facets constructed in place (refs 1 at +0, the
// facet base vtable 0x80191F68 at +0xC, delete-when-zero flag 0 at +8, then the final vtable) at 0x80245F70 / 0x80245FA0 /
// 0x80245FF8 / 0x80246040 / 0x80246050, the two time facets at 0x80246060 / 0x80246348 which also build their
// __timepunct at +0x14 (0x800EDBD0, then 0x800DF790), moneypunct<char, false/true> at 0x80245FB8 / 0x80245FD8
// (0x800D8914 / 0x800D8CE8 with refs 1), two more plain facets at 0x80246020 / 0x80246030 and the messages facet at
// 0x80246008 (0x800E1738 with the catalog record 0x80259F00). The setjmp EH frames are stack-only.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define FACET_VT 0x80191F68u

extern "C" {
uint32_t func_80088140(void);                                              // __get_eh_context
uint32_t func_800D2C3C(uint32_t self, uint32_t name);                      // named object ctor
void func_800D8524(uint32_t self, uint32_t table, int del, uint32_t refs);   // ctype<char> ctor
void func_800EDBD0(uint32_t self);                                         // __timepunct base init
void func_800DF790(uint32_t self);                                         // __timepunct table setup
void func_800D8914(uint32_t self, uint32_t refs);                          // moneypunct<char, false> ctor
void func_800D8CE8(uint32_t self, uint32_t refs);                          // moneypunct<char, true> ctor
void func_800E1738(uint32_t self, uint32_t cat);                           // messages ctor

static inline void facet(uint32_t obj, uint32_t vt) {
    W(obj) = 1;
    W(obj + 0xC) = FACET_VT;
    W(obj + 8) = 0;
    W(obj + 0xC) = vt;
}

void func_800D2F78(void) {
    func_80088140();
    func_800D2C3C(0x80245F50u, 0x800FA37Cu);
    uint32_t v = W(0x80259940u);
    W(0x80245F50u) = 0x8019065Cu;
    W(0x80245F54u) = v;
    func_800D8524(0x80245F80u, 0, 0, 1);
    facet(0x80245F70u, 0x80192268u);
    facet(0x80245FA0u, 0x80192218u);
    facet(0x80245FF8u, 0x801923B0u);
    facet(0x80246040u, 0x80191E80u);
    facet(0x80246050u, 0x80191E28u);
    facet(0x80246060u, 0x80191DE0u);
    func_800EDBD0(0x80246074u);
    func_800DF790(0x80246074u);
    facet(0x80246348u, 0x80191DC0u);
    func_800EDBD0(0x8024635Cu);
    func_800DF790(0x8024635Cu);
    func_800D8914(0x80245FB8u, 1);
    func_800D8CE8(0x80245FD8u, 1);
    facet(0x80246020u, 0x80191F18u);
    facet(0x80246030u, 0x80191EF0u);
    func_800E1738(0x80246008u, 0x80259F00u);
}
}
