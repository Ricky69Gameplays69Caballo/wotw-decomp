// libstdc++ (GCC 2.95) ios_base::Init: the constructor (0x800D1C48) bumps the reference count at 0x80259938 and builds
// the standard streams (0x800D1F44) on the first reference; the destructor (0x800D1C8C) tears them down (0x800D2A2C) on
// the last one and frees the object when asked. 0x800D1CE0 creates a heap filebuf (0x134 bytes, ctor 0x800D4E18) for a
// C FILE: it attaches the FILE's descriptor (short at +0xE) with the given mode through 0x800D449C on the buffer part
// (+0xD4) and, when that did not open, destroys it through its virtual deleting destructor (thunk vtable at +0xD0,
// slot +8) and returns 0. The setjmp EH frame around the constructor is stack-only.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define REFS (*(volatile int32_t *)0x80259938u)

typedef void (*DtorFn)(uint32_t self, int flags);

extern "C" {
void func_800D1F44(void);                                   // build the standard streams
void func_800D2A2C(void);                                   // destroy the standard streams
void func_800C6FC8(uint32_t p);                             // operator delete
uint32_t func_80088140(void);                               // __get_eh_context
uint32_t func_800C6F38(uint32_t n);                         // operator new
uint32_t func_800D4E18(uint32_t self);                      // filebuf constructor
void func_800D449C(uint32_t self, int fd, uint32_t mode);   // attach a descriptor

uint32_t func_800D1C48(uint32_t self) {
    if (++REFS == 1)
        func_800D1F44();
    return self;
}

void func_800D1C8C(uint32_t self, uint32_t flags) {
    if (--REFS == 0)
        func_800D2A2C();
    if (flags & 1)
        func_800C6FC8(self);
}

uint32_t func_800D1CE0(uint32_t fp, uint32_t mode) {
    func_80088140();
    uint32_t obj = func_800D4E18(func_800C6F38(0x134));
    func_800D449C(obj + 0xD4, (int16_t)(W(fp + 0xC) & 0xFFFF), mode);
    if (B(obj + 0xD4 + 0xC) == 0) {
        if (obj) {
            uint32_t vt = W(obj + 0xD0);
            ((DtorFn)W(vt + 0xC))(obj + (int16_t)(W(vt + 8) >> 16), 3);
        }
        obj = 0;
    }
    return obj;
}
}
