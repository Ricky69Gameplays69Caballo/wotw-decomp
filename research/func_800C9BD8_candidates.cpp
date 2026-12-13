#include <stdint.h>

extern "C" int func_800C9BD8(const char *const *left, const char *const *right) {
    if (left == right) {
        return 1;
    }
    using Compare = int (*)(const char *, const char *);
    const Compare compare = reinterpret_cast<Compare>(0x80082A2Cu);
    return compare(*left, *right) == 0 ? 1 : 0;
}
