// Two identical debug prints (0x800C03A8, 0x800C0460): when debug output is enabled (small-data word 0x80259748)
// they format the arguments (vsprintf 0x800826D0) into a 1 KB buffer and print it (printf 0x8008254C).
#include <stdint.h>
#include <stdarg.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define DEBUG_ON W(0x802613A0u - 0x7C58)

extern "C" {
int func_800826D0(char *buf, const char *fmt, va_list ap);      // vsprintf
int func_8008254C(const char *fmt, ...);                        // printf

void func_800C03A8(const char *fmt, ...) {
    char buf[0x400];
    va_list ap;
    va_start(ap, fmt);
    if (DEBUG_ON != 0) {
        func_800826D0(buf, fmt, ap);
        func_8008254C(buf);
    }
    va_end(ap);
}

void func_800C0460(const char *fmt, ...) {
    char buf[0x400];
    va_list ap;
    va_start(ap, fmt);
    if (DEBUG_ON != 0) {
        func_800826D0(buf, fmt, ap);
        func_8008254C(buf);
    }
    va_end(ap);
}
}
