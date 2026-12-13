#include <stdint.h>

extern "C" {
struct Func8004AFACC454CountdownInput {
    uint32_t instance;
    uint32_t r22;
    uint32_t r29;
    uint32_t cr3_equal;
};

struct Func8004AFACC454CountdownOutput {
    uint32_t route;
    uint32_t r29;
};

// Reconstructs the C454 CR3/mask and floating countdown branches to C4E0.
void Func8004AFACC454CountdownPath(
    const Func8004AFACC454CountdownInput *input,
    Func8004AFACC454CountdownOutput *output) {
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    uint32_t r29 = input->r29;
    if (input->cr3_equal != 0) {
        *reinterpret_cast<float *>(self + 0x2C8) =
            *reinterpret_cast<const float *>(0x800F4AD0u);
    } else if ((input->r22 & 4u) == 0) {
        volatile float countdown = *reinterpret_cast<const float *>(self + 0x2C8);
        if (countdown <= 0.0f) {
            r29 |= 4u;
            *reinterpret_cast<float *>(self + 0x2C8) =
                *reinterpret_cast<const float *>(0x800F4AE4u);
        } else {
            const uint32_t fpsInteger = *reinterpret_cast<volatile const uint32_t *>(0x800FC960u);
            volatile float fps = static_cast<float>(fpsInteger);
            volatile float step = *reinterpret_cast<const float *>(0x800F4AE0u) / fps;
            *reinterpret_cast<float *>(self + 0x2C8) = countdown - step;
        }
    }
    output->r29 = r29;
    output->route = 0x8004C4E0u;
}
}
