#include <stdint.h>

extern "C" {
struct Func8004AFACZeroTargetTimerInput {
    uint32_t instance;
};

struct Func8004AFACZeroTargetTimerOutput {
    uint32_t route;
};

// Reconstructs the zero-target timer normalization at 0x8004C0A8-0x8004C0DC.
// The enclosing path has already selected a zero target and loaded FPS into
// f11; this candidate derives the same single-precision value from the FPS global.
void Func8004AFACZeroTargetTimerPath(
    const Func8004AFACZeroTargetTimerInput *input,
    Func8004AFACZeroTargetTimerOutput *output) {
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    *reinterpret_cast<int16_t *>(self + 0x18) = -1;
    *reinterpret_cast<float *>(self + 0x34) = 0.0f;

    const uint32_t fpsInteger = *reinterpret_cast<volatile const uint32_t *>(0x800FC960u);
    const float fps = static_cast<float>(fpsInteger);
    const float countdown = *reinterpret_cast<const float *>(self + 0x1C);
    if (countdown >= 0.0f) {
        volatile float frameStep = *reinterpret_cast<const float *>(0x800F4B20u) / fps;
        volatile float updated = countdown - frameStep;
        *reinterpret_cast<float *>(self + 0x1C) = updated;
    }
    output->route = 0x8004C0DC;
}
}
