#include <stdint.h>

extern "C" uint32_t func_800BC4E4(void *record);

static volatile uint32_t *const g_render_admission_enabled =
    reinterpret_cast<volatile uint32_t *>(0x801887F8u);

// Models the entry admission block in PSR_ClipAndAddObjectToRenderList.
// Returns one when execution continues at 0x800B8BD8 and zero on early reject.
extern "C" uint32_t PSRClipAdmissionGatePath(void *record) {
    if (*g_render_admission_enabled != 0) {
        uint8_t *child = *reinterpret_cast<uint8_t **>(
            static_cast<uint8_t *>(record) + 0x94);
        if (child == 0 || (*reinterpret_cast<uint16_t *>(child + 0xEA) & 0x20) == 0) {
            if (func_800BC4E4(record) != 0)
                return 0;
        }
    }
    return 1;
}
