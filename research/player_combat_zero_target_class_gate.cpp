#include <stdint.h>

extern "C" {
struct Func8004AFACZeroTargetClassGateInput {
    uint32_t instance;
    uint32_t current_target;
    uint32_t desired_target;
    uint32_t stack_frame;
    int32_t target_class;
};

struct Func8004AFACZeroTargetClassGateOutput {
    uint32_t route;
    float distance_threshold;
    uint32_t stack_flag;
};

// Reconstructs the zero-target class-specific threshold selection at
// 0x8004C0DC-0x8004C178; the C178 join precedes the caller's CR4 gate.
void Func8004AFACZeroTargetClassGatePath(
    const Func8004AFACZeroTargetClassGateInput *input,
    Func8004AFACZeroTargetClassGateOutput *output) {
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    const float currentY = *reinterpret_cast<const float *>(input->current_target + 4);
    const float desiredY = *reinterpret_cast<const float *>(input->desired_target + 4);
    const int32_t targetClass = input->target_class;
    float threshold = 0.0f;

    if (targetClass == 0 || targetClass == 1) {
        const int16_t angleIndex = *reinterpret_cast<const int16_t *>(self + 0x132);
        volatile float angle = static_cast<float>(static_cast<int32_t>(angleIndex) * 10);
        volatile float candidate = 75.0f - angle;
        threshold = candidate < 15.0f ? 15.0f : candidate;
    } else if (targetClass >= 2 && targetClass <= 4) {
        threshold = 30.0f;
        volatile float verticalDelta = desiredY - currentY;
        const float magnitude = verticalDelta < 0.0f ? -verticalDelta : verticalDelta;
        if (magnitude > 6.5f)
            *reinterpret_cast<uint32_t *>(input->stack_frame + 0x78) = 0;
    }

    output->route = 0x8004C178;
    output->distance_threshold = threshold;
    output->stack_flag = *reinterpret_cast<const uint32_t *>(input->stack_frame + 0x78);
}
}
