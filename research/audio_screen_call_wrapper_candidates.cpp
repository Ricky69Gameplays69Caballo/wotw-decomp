#include <stdint.h>

extern "C" void func_800BBCE8(void) {
    using SubmitScreenCall = void (*)(uint32_t, const uint32_t *, float, float,
                                     float, float);
    const uint32_t caller_return = static_cast<uint32_t>(
        reinterpret_cast<uintptr_t>(__builtin_return_address(0)));
    reinterpret_cast<SubmitScreenCall>(0x800AA2E4u)(
        0, &caller_return, 0.0f, 0.0f, 0.0f, 0.0f);
}
