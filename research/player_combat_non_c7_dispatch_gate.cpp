#include <stdint.h>

extern "C" {
struct Func8004AFACNonC7DispatchGateInput {
    uint32_t instance;
    uint32_t global_state;
    uint32_t r28;
    uint32_t r29;
};

struct Func8004AFACNonC7DispatchGateOutput {
    uint32_t route;
    uint32_t r28;
    uint32_t r29;
    float f0;
};

// Reconstructs the non-C7 stored-target gate at 0x8004BFE4. The candidate
// ends at C090, immediately before the shared func_8004D7F4 argument setup.
void Func8004AFACNonC7DispatchGatePath(
    const Func8004AFACNonC7DispatchGateInput *input,
    Func8004AFACNonC7DispatchGateOutput *output) {
    output->r28 = input->r28;
    output->r29 = input->r29;
    output->f0 = 0.0f;

    const uint8_t *self = reinterpret_cast<const uint8_t *>(input->instance);
    const uint8_t globalState = *reinterpret_cast<const uint8_t *>(
        input->global_state - 0x4C94u);
    if (*reinterpret_cast<const uint32_t *>(self + 0x300) != 0 && globalState == 2) {
        output->route = 0x8004C418;
        return;
    }

    // The DOL has prepared its route flag in r10 by C090, but has not yet
    // committed it to r29; that commit occurs at C098, beyond this segment.
    output->route = 0x8004C090;
    output->f0 = *reinterpret_cast<const float *>(0x800F4AD0u);
}
}
