// Dolphin OS: OSClearStack (0x8008E79C), __OSGetSystemTime (0x8008E868), __init_cpp (0x8008E8EC).
#include <stdint.h>
extern "C" {

typedef int64_t OSTime;
struct OSThreadView { uint8_t pad[0x308]; uint32_t *stackEnd; };

uint32_t func_8008A558(void);        // OSGetStackPointer
int func_8008B060(void);             // OSDisableInterrupts
int func_8008B088(int);              // OSRestoreInterrupts
OSTime func_8008E848(void);          // OSGetTime

#define __OSCurrentThread (*reinterpret_cast<OSThreadView **>(0x800000E4u))
#define __OSTimeOffset (*reinterpret_cast<OSTime *>(0x800030D8u))

void OSClearStack(uint8_t val) {
    uint32_t sp;
    uint32_t *p;
    uint32_t pattern = (uint32_t)val << 24 | (uint32_t)val << 16 | (uint32_t)val << 8 | val;
    sp = func_8008A558();
    for (p = __OSCurrentThread->stackEnd + 1; p < (uint32_t *)sp; p++) *p = pattern;
}

OSTime __OSGetSystemTime(void) {
    int enabled;
    OSTime result;
    enabled = func_8008B060();
    result = func_8008E848() + __OSTimeOffset;
    func_8008B088(enabled);
    return result;
}

void __init_cpp(void) {
    void (**ctor)(void) = (void (**)(void))0x80189E08u;
    while (*ctor) {
        (*ctor)();
        ctor++;
    }
}
}
