#include "types.h"

extern "C" {
void func_8008254C(const char *format, ...);

void func_800BF4C4(const char *message) {
    func_8008254C(message);
    func_8008254C((const char *)0x800F8ABC);
}
}
