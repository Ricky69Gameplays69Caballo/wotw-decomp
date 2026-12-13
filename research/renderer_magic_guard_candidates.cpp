#include <stdint.h>

extern "C" void OSReport(const char *format, ...);
extern "C" void PPCHalt(void);

static volatile uint32_t *const g_render_magic =
    reinterpret_cast<volatile uint32_t *>(0x801FA384u);
static const char *const g_guard_message =
    reinterpret_cast<const char *>(0x800F86D8u);

extern "C" uint32_t func_800BCF18(uint32_t incoming_r3) {
    if (*g_render_magic != 0x12345678u) {
        OSReport(g_guard_message);
        PPCHalt();
        return 0;
    }
    return incoming_r3;
}
