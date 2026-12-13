#include <stdint.h>

extern "C" {
struct Func8004AFACNoTargetTimerInput {
    uint32_t instance;
    uint32_t r16;
    uint32_t r28;
    uint32_t r29;
};

struct Func8004AFACNoTargetTimerOutput {
    uint32_t route;
    uint32_t r28;
    uint32_t r29;
};

// Reconstructs the no-target timer continuation at 0x8004BDBC. On expiration
// it sets route flag 0x8 and returns to C418; otherwise it joins at BE30.
void Func8004AFACNoTargetTimerPath(
    const Func8004AFACNoTargetTimerInput *input,
    Func8004AFACNoTargetTimerOutput *output) {
    output->r28 = input->r28;
    output->r29 = input->r29;
    if (input->r16 != 0) {
        output->route = 0x8004C418;
        return;
    }

    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    const uint32_t fps = *reinterpret_cast<volatile const uint32_t *>(0x800FC960u);
    const float frameRate = static_cast<float>(fps);
    const float step = *reinterpret_cast<const float *>(0x800F4AE0u) / frameRate;
    volatile float nextTimer = *reinterpret_cast<const float *>(self + 0x2D4) + step;
    *reinterpret_cast<float *>(self + 0x2D4) = nextTimer;

    const float expiry = *reinterpret_cast<const float *>(0x800F4B10u);
    if (!(nextTimer < expiry)) {
        // The DOL uses `oris r10,r29,8`, setting bit 19 (0x00080000).
        output->r29 |= 0x00080000u;
        output->route = 0x8004C418;
        return;
    }
    // Both actor-state branches converge here; the C7 case falls through and
    // other states take the branch at 0x8004BE30.
    output->route = 0x8004BE30;
}
}
