#include <stdint.h>

extern "C" {
struct Func8004AFACZeroTargetPropertyRollInput {
    uint32_t instance;
    uint32_t property_object;
    uint32_t stack_frame;
};

struct Func8004AFACZeroTargetPropertyRollOutput {
    uint32_t route;
};

typedef int32_t (*BoundedRandom)(int32_t, int32_t);

// Reconstructs the property-state random delay and stored-counter gate at
// 0x8004C378 through C3E0/C418. The DOL bounded-random helper is a dependency.
void Func8004AFACZeroTargetPropertyRollPath(
    const Func8004AFACZeroTargetPropertyRollInput *input,
    Func8004AFACZeroTargetPropertyRollOutput *output) {
    uint8_t *self = reinterpret_cast<uint8_t *>(input->instance);
    *reinterpret_cast<uint32_t *>(input->stack_frame + 0x84) = 1;
    const uint16_t propertyFlags = *reinterpret_cast<const uint16_t *>(
        input->property_object + 0x873Cu);
    if ((propertyFlags & 0x400u) != 0) {
        BoundedRandom randomNumber = reinterpret_cast<BoundedRandom>(0x80004C18u);
        const int32_t roll = randomNumber(0, 100);
        const int8_t threshold = *reinterpret_cast<const int8_t *>(self + 0x2F2);
        const uint16_t delay = roll > threshold
            ? *reinterpret_cast<volatile const uint16_t *>(0x800FC962u)
            : 0;
        *reinterpret_cast<int16_t *>(self + 0x5C) = static_cast<int16_t>(delay);
    }

    const int16_t counter = *reinterpret_cast<const int16_t *>(self + 0x5C);
    if (counter > 0) {
        *reinterpret_cast<int16_t *>(self + 0x5C) = static_cast<int16_t>(counter - 1);
        output->route = 0x8004C418;
    } else {
        output->route = 0x8004C3E0;
    }
}
}
