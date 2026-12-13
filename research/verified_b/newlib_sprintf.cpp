// newlib stdio/sprintf.c: sprintf (0x800825F8). Formats into str through a string FILE on the stack (__SWR | __SSTR,
// unbounded size, reent = _impure_ptr) with vfprintf (0x80083524), then NUL-terminates.
#include <stdint.h>
#include <stdarg.h>
extern "C" {

int func_80083524(void *fp, const char *fmt, va_list ap);   // vfprintf

int sprintf(char *str, const char *fmt, ...) {
    uint8_t f[0x60];      // FILE: _p 0, _w 8, _flags 0xC, _bf {_base 0x10, _size 0x14}, _data 0x5C
    va_list ap;
    int ret;

    *(char **)(f + 0) = str;
    *(int32_t *)(f + 8) = 0x7FFFFFFF;
    *(int16_t *)(f + 0xC) = 0x208;
    *(char **)(f + 0x10) = str;
    *(int32_t *)(f + 0x14) = 0x7FFFFFFF;
    *(void **)(f + 0x5C) = *(void **)(0x802613A0u - 0x7ED4);
    va_start(ap, fmt);
    ret = func_80083524(f, fmt, ap);
    va_end(ap);
    **(char **)f = 0;
    return ret;
}
}
