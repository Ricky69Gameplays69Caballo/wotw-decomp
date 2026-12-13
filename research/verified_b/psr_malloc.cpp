// PSR_Malloc (0x800B9E80). Allocates through the installed override (0x8018887C) if any, else through the
// installed allocator (0x80188878), reporting a failed request (format 0x800F8470); with neither installed it
// reports the missing allocator (0x800F84D0). A zero size returns null.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define OVERRIDE W(0x8018887Cu)
#define ALLOCATOR W(0x80188878u)

extern "C" void func_8008A9B4(const char *fmt, ...);            // OSReport

extern "C" void *func_800B9E80(uint32_t size, int align, int flags) {
    if (size == 0)
        return 0;
    uint32_t over = OVERRIDE;
    if (over != 0)
        return ((void *(*)(uint32_t, int, int))over)(size, align, flags);
    uint32_t alloc = ALLOCATOR;
    if (alloc != 0) {
        void *p = ((void *(*)(uint32_t, int, int))alloc)(size, align, flags);
        if (p == 0)
            func_8008A9B4((const char *)0x800F8470u, size);
        return p;
    }
    func_8008A9B4((const char *)0x800F84D0u);
    return 0;
}
