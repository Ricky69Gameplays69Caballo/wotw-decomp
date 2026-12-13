// Fatal stop (0x800C9198): OSPanic (0x8008AA34) with no file / line, the message 0x800F9F20 and the caller's call
// site (return address - 4).
#include <stdint.h>

extern "C" void func_8008AA34(const char *file, int line, const char *msg, ...);   // OSPanic

extern "C" void func_800C9198(void) {
    func_8008AA34(0, 0, (const char *)0x800F9F20u, (uint8_t *)__builtin_return_address(0) - 4);
}
