#include <stdint.h>

extern "C" {
struct Func8004AFACZeroTargetContinuationGateInput {
    uint32_t instance;
    int32_t target_class;
    uint32_t saved_cr_from_class_zero_compare;
    uint32_t saved_cr_from_class_seven_compare;
};

struct Func8004AFACZeroTargetContinuationGateOutput {
    uint32_t route;
};

// Reconstructs the zero-target countdown and class routing at 0x8004C1EC.
void Func8004AFACZeroTargetContinuationGatePath(
    const Func8004AFACZeroTargetContinuationGateInput *input,
    Func8004AFACZeroTargetContinuationGateOutput *output) {
    const float countdown = *reinterpret_cast<const float *>(input->instance + 0x1Cu);
    if (!(countdown < 0.0f)) {
        output->route = 0x8004C418;
        return;
    }

    if (input->target_class > 4) {
        const bool classSevenEqual = ((input->saved_cr_from_class_seven_compare >> 28) & 2u) != 0;
        output->route = classSevenEqual ? 0x8004C224 : 0x8004C418;
    } else if (input->target_class >= 2) {
        output->route = 0x8004C2DC;
    } else {
        const bool classZeroWasLess = ((input->saved_cr_from_class_zero_compare >> 28) & 8u) != 0;
        output->route = classZeroWasLess ? 0x8004C418 : 0x8004C224;
    }
}
}
