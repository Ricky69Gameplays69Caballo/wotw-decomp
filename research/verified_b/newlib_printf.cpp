// newlib stdio/printf.c: printf (0x8008254C). Points stdout's reent at _impure_ptr and formats through vfprintf
// (0x80083524).
#include <stdint.h>
#include <stdarg.h>
extern "C" {

int func_80083524(void *fp, const char *fmt, va_list ap);   // vfprintf

int func_8008254C(const char *fmt, ...) {
    va_list ap;
    int ret;
    uint8_t *r = *(uint8_t **)(0x802613A0u - 0x7ED4);         // _impure_ptr
    *(void **)(*(uint8_t **)(r + 8) + 0x5C) = r;              // stdout->_data
    va_start(ap, fmt);
    ret = func_80083524(*(void **)(r + 8), fmt, ap);
    va_end(ap);
    return ret;
}
}
