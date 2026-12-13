// PSR screen capture texture init (0x800B7FD0). When capture is enabled (0x801887E0) it allocates the 320x240
// RGB565 capture buffer (0x801887F0), clears and flushes it and initialises its texture object (0x801F7A08,
// GXInitTexObj 0x800A7350); otherwise the buffer is null. The capture-ready flag (0x801887F4) is cleared.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define ENABLED W(0x801887E0u)
#define BUFFER W(0x801887F0u)
#define READY W(0x801887F4u)

extern "C" {
void *func_800B9E80(uint32_t size, int align, int flags);        // PSR_Malloc
void *func_80082874(void *p, int c, uint32_t n);                // memset
void func_80089D20(void *addr, uint32_t len);                   // DCFlushRange
void func_800A7350(void *obj, void *image, int w, int h, int fmt, int wrapS, int wrapT, int mipmap);   // GXInitTexObj
}

extern "C" void func_800B7FD0(void) {
    if (ENABLED == 0) {
        BUFFER = 0;
        return;
    }
    BUFFER = (uint32_t)func_800B9E80(0x25880, 0x40, 0);
    if (BUFFER != 0) {
        func_80082874((void *)BUFFER, 0, 0x25800);
        func_80089D20((void *)BUFFER, 0x25800);
        func_800A7350((void *)0x801F7A08u, (void *)BUFFER, 0x140, 0xF0, 4, 0, 0, 0);
    }
    READY = 0;
}
