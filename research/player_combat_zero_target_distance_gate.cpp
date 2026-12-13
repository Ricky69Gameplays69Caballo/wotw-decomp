#include <stdint.h>

extern "C" {
struct Func8004AFACZeroTargetDistanceGateInput {
    uint32_t instance;
    uint32_t stack_frame;
    int32_t target_class;
    uint32_t condition_register;
    float selected_threshold;
};

struct Func8004AFACZeroTargetDistanceGateOutput {
    uint32_t route;
    float final_threshold;
    uint32_t saved_condition_register;
};

// Reconstructs the CR4, class-7 override, distance and countdown gate from
// 0x8004C178 through the C1BC continuation.
void Func8004AFACZeroTargetDistanceGatePath(
    const Func8004AFACZeroTargetDistanceGateInput *input,
    Func8004AFACZeroTargetDistanceGateOutput *output) {
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    float threshold = input->selected_threshold;
    const uint32_t cr = input->condition_register;
    const bool cr4Equal = ((cr >> 12) & 0x2u) != 0;
    if (cr4Equal)
        threshold = 0.0f;

    uint32_t cr0;
    if (input->target_class < 7)
        cr0 = 0x8u;
    else if (input->target_class > 7)
        cr0 = 0x4u;
    else
        cr0 = 0x2u;
    const uint32_t savedCr = (cr & 0x0FFFFFFFu) | (cr0 << 28);

    if (input->target_class == 7)
        threshold = 200.0f;

    const float distance = *reinterpret_cast<const float *>(self + 0x8C);
    const uint32_t stackFlag = *reinterpret_cast<const uint32_t *>(input->stack_frame + 0x78);
    // PPC's bge treats unordered fcmpu results as not-less-than, so NaN skips
    // this store just as it does in the original branch sequence.
    if (distance < threshold && stackFlag != 0)
        *reinterpret_cast<float *>(self + 0x1C) =
            *reinterpret_cast<const float *>(0x800F4AE8u);

    output->route = 0x8004C1BC;
    output->final_threshold = threshold;
    output->saved_condition_register = savedCr;
}
}
