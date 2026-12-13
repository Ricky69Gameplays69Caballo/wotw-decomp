#include <stdint.h>

extern "C" void func_800C16A0(void) {
    const volatile int32_t *diagnostic_enabled =
        reinterpret_cast<const volatile int32_t *>(0x80259730u);
    if (*diagnostic_enabled != 0) {
        using PrintDiagnostic = void (*)(const char *, ...);
        using ReportFailure = void (*)(void);
        reinterpret_cast<PrintDiagnostic>(0x800C03A8u)(
            reinterpret_cast<const char *>(0x800F9304u));
        reinterpret_cast<ReportFailure>(0x800C191Cu)();
    }
}
