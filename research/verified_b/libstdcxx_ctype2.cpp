// GNU libstdc++ (GCC 2.95) moneypunct<char>::moneypunct(refs) (0x800D8914): facet base (refcount 1, vtable
// 0x80191F68, delete flag = refs == 0), then the moneypunct vtable 0x80192350 and the default pos / neg patterns
// (0x800D88E0). EH cleanup frames are stack-only and unlinked before returning; only the normal path is expressed.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80088140(void);                     // __get_eh_context
void func_800D88E0(uint32_t pos, uint32_t neg);   // default money patterns

uint32_t func_800D8914(uint32_t self, uint32_t refs) {
    func_80088140();
    W(self) = 1;
    W(self + 0xC) = 0x80191F68u;
    W(self + 8) = refs == 0;
    W(self + 0xC) = 0x80192350u;
    func_800D88E0(self + 0x14, self + 0x18);
    return self;
}
}
