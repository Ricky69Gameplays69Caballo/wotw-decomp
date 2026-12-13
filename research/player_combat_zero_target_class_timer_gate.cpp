#include <stdint.h>

extern "C" {
struct Func8004AFACZeroTargetClassTimerGateInput {
    uint32_t instance;
    uint32_t stack_frame;
    uint32_t r28;
    uint32_t r29;
};

struct Func8004AFACZeroTargetClassTimerGateOutput {
    uint32_t route;
    uint32_t r28;
    uint32_t r29;
};

// Reconstructs the class 2-4 timer/distance gate from 0x8004C2DC through
// the C378 continuation or shared C418 exit.
void Func8004AFACZeroTargetClassTimerGatePath(
    const Func8004AFACZeroTargetClassTimerGateInput *input,
    Func8004AFACZeroTargetClassTimerGateOutput *output) {
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    const float countdown = *reinterpret_cast<const float *>(self + 0x20);
    *reinterpret_cast<float *>(self + 0x0C) =
        *reinterpret_cast<const float *>(0x800F4AE8u);

    float updatedCountdown = countdown;
    if (countdown >= 0.0f) {
        const uint32_t fpsInteger = *reinterpret_cast<volatile const uint32_t *>(0x800FC960u);
        const float fps = static_cast<float>(fpsInteger);
        volatile float frameStep = *reinterpret_cast<const float *>(0x800F4B20u) / fps;
        volatile float updated = countdown - frameStep;
        updatedCountdown = updated;
        *reinterpret_cast<float *>(self + 0x20) = updatedCountdown;
    }

    const float distance = *reinterpret_cast<const float *>(self + 0x8C);
    const uint32_t stackFlag = *reinterpret_cast<const uint32_t *>(input->stack_frame + 0x78);
    output->r28 = input->r28;
    output->r29 = input->r29;
    if (!(distance > 30.0f) && stackFlag != 0) {
        output->route = 0x8004C378;
    } else if (updatedCountdown >= 0.0f) {
        output->r29 |= 0x00004000u;
        output->route = 0x8004C418;
    } else {
        output->route = 0x8004C378;
    }
}
}
