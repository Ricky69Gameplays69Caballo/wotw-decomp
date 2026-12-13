// vfprintf front end (0x80083524). Scans the format for a floating-point conversion (after a '%', skipping flag /
// width / precision characters up to '@', a conversion letter L, E, G, e, f or g) and formats with the full
// vfprintf (0x800835FC) if it finds one, else with the integer-only copy (0x80084B14). Both take the stream's reent.
#include <stdint.h>
#include <stdarg.h>
extern "C" {

int func_800835FC(void *reent, void *fp, const char *fmt, va_list ap);   // vfprintf with floating point
int func_80084B14(void *reent, void *fp, const char *fmt, va_list ap);   // vfprintf, integers only

int func_80083524(void *fp, const char *fmt, va_list ap) {
    const volatile char *p = fmt;
    if (*p != 0) {
        do {
            if (*p == '%' && p[1] != 0) {
                char c = *++p;
                void *reent = *(void **)((uint8_t *)fp + 0x5C);
                while ((signed char)c <= 0x40 && p[1] != 0)
                    c = *++p;
                switch ((signed char)*p) {
                case 'L':
                case 'E':
                case 'G':
                case 'e':
                case 'f':
                case 'g':
                    return func_800835FC(reent, fp, fmt, ap);
                }
            }
        } while (*++p != 0);
    }
    return func_80084B14(*(void **)((uint8_t *)fp + 0x5C), fp, fmt, ap);
}
}
