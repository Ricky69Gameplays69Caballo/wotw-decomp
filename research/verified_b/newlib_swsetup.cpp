// newlib stdio/wsetup.c: __swsetup (0x800C99F8). Makes a stream writable: binds it to _impure_ptr if it has no
// reent, runs __sinit (0x800C7E20) once per reent, refuses streams that cannot write, drops read state, gets a
// buffer (__smakebuf 0x800C835C) and sets the write count for line-buffered / unbuffered / fully buffered output.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define __SLBF 0x0001
#define __SNBF 0x0002
#define __SRD 0x0004
#define __SWR 0x0008
#define __SRW 0x0010
#define __SEOF 0x0020

extern "C" {
void func_800C7E20(void *reent);                                // __sinit
void func_800C835C(uint8_t *fp);                                // __smakebuf

int func_800C99F8(uint8_t *fp) {
    uint32_t f = (uint32_t)fp;
    if (W(f + 0x5C) == 0)
        W(f + 0x5C) = W(0x802613A0u - 0x7ED4);                  // _impure_ptr
    if (W(W(f + 0x5C) + 0x38) == 0)
        func_800C7E20((void *)W(f + 0x5C));
    uint16_t flags = H(f + 0xC);
    if (!(flags & __SWR)) {
        if (!(flags & __SRW))
            return -1;
        if (flags & __SRD) {
            uint32_t base = W(f + 0x10);
            H(f + 0xC) = flags & ~(__SRD | __SEOF);
            W(f + 4) = 0;                                       // _r
            W(f + 0) = base;                                    // _p = _bf._base
        }
        H(f + 0xC) = H(f + 0xC) | __SWR;
    }
    if (W(f + 0x10) == 0)
        func_800C835C(fp);
    flags = H(f + 0xC);
    if (flags & __SLBF) {
        W(f + 8) = 0;
        W(f + 0x18) = -W(f + 0x14);                             // _lbfsize = -_bf._size
    } else {
        W(f + 8) = (flags & __SNBF) ? 0 : W(f + 0x14);
    }
    return 0;
}
}
