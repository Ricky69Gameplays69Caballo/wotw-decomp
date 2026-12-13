// Dolphin OS OSError.c / OSContext.c pieces: __OSContextInit (0x8008A96C), OSReport (0x8008A9B4), OSPanic (0x8008AA34).
#include <stdarg.h>
#include <stdint.h>
extern "C" {

int func_800C87D8(const char *fmt, va_list ap);                        // vprintf
void func_800928AC(const char *fmt, ...);                              // DBPrintf
void func_80088E08(int exception, void *handler);                      // __OSSetExceptionHandler
int func_8008B060(void);                                               // OSDisableInterrupts
uint32_t *func_8008A558(void);                                         // OSGetStackPointer
void func_80088400(void);                                              // PPCHalt
void OSReport(const char *msg, ...);

#define FPUContext (*reinterpret_cast<uint32_t *>(0x800000D8u))

void __OSContextInit(void) {
    func_80088E08(7, (void *)0x8008A8E8);                              // FP-unavailable exception handler
    FPUContext = 0;
    func_800928AC((const char *)0x80184F94);                           // "FPU-unavailable handler installed\n"
}

void OSReport(const char *msg, ...) {
    va_list marker;
    va_start(marker, msg);
    func_800C87D8(msg, marker);
    va_end(marker);
}

void OSPanic(const char *file, int line, const char *msg, ...) {
    va_list marker;
    uint32_t i;
    uint32_t *p;

    func_8008B060();
    va_start(marker, msg);
    func_800C87D8(msg, marker);
    va_end(marker);
    OSReport((const char *)0x80184FB8, file, line);                    // " in \"%s\" on line %d.\n"
    OSReport((const char *)0x80184FD0);                                // "\nAddress:      Back Chain    LR Save\n"
    for (i = 0, p = func_8008A558(); p && (uint32_t)p != 0xffffffff && i++ < 16; p = (uint32_t *)*p) {
        OSReport((const char *)0x80184FF8, p, p[0], p[1]);             // "0x%08x:   0x%08x    0x%08x\n"
    }
    func_80088400();
}
}
