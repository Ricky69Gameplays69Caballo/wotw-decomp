// Dolphin DB.c: __DBExceptionDestinationAux (0x80092838), DBPrintf (0x800928AC); DSP debug print stub __DSP_debug_printf (0x800D0C10).
#include <stdarg.h>
#include <stdint.h>
extern "C" {

void func_8008A9B4(const char *fmt, ...);   // OSReport
void func_8008A640(void *context);          // OSDumpContext
void func_80088400(void);                   // PPCHalt

void __DBExceptionDestinationAux(void) {
    uint32_t *contextAddr = (uint32_t *)0x000000C0u;               // physical address of the saved exception context pointer
    void *context = (void *)(*contextAddr + 0x80000000u);          // OSPhysicalToCached
    func_8008A9B4((const char *)0x80185E98u);                      // "DBExceptionDestination\n"
    func_8008A640(context);
    func_80088400();
}

void DBPrintf(const char *format, ...) {          // compiled-out debug print: only the va_list spill remains
    va_list args;
    va_start(args, format);
    va_end(args);
}

void __DSP_debug_printf(const char *format, ...) {
    va_list args;
    va_start(args, format);
    va_end(args);
}
}
